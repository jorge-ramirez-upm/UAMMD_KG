#include "graph.hpp"

#include <filesystem>
#include <fstream>
#include <iomanip>
#include <sstream>
#include <zlib.h>

namespace fs=std::filesystem;
constexpr int bead_stride=100000;
constexpr int topology_stride=10000;
constexpr int blocks=10;

template<class T>
T field(std::istream& source) {
  T value{};
  check(bool(source.read(reinterpret_cast<char*>(&value),sizeof(value))),"truncated bead record");
  return value;
}

struct Atom { int molecule,type,star=-1; };
struct Beads {
  std::ifstream input;
  Point box{};
  std::vector<Atom> atoms;
  std::vector<Pair> ordered;
  std::vector<Point> points;

  Beads(const fs::path& path,int stars,int f):input(path,std::ios::binary) {
    const uint16_t endian=1;
    check(*reinterpret_cast<const unsigned char*>(&endian)==1 &&
          sizeof(float)==4 && sizeof(double)==8,"unsupported binary host");
    std::array<char,16> magic{};
    check(bool(input.read(magic.data(),magic.size())) &&
          std::string(magic.data(),15)=="KG_BEADS_BIN_V2" && magic[15]==0,"bead magic differs");
    check(field<uint32_t>(input)==2,"bead version differs");
    const auto n=field<uint64_t>(input), bonds=field<uint64_t>(input);
    check(n>0 && n<=10000000 && bonds<n,"invalid bead counts");
    for (double& length : box) {
      const auto lo=field<double>(input),hi=field<double>(input);
      length=hi-lo;
      check(std::isfinite(length) && length>3.0,"invalid orthorhombic box");
    }
    atoms.reserve(n);
    std::set<int> molecules;
    for (uint64_t i=0;i<n;++i) {
      const auto id=field<int32_t>(input),mol=field<int32_t>(input),kind=field<int32_t>(input);
      check(id==int64_t(i+1) && mol>0 && kind>=1 && kind<=3,"invalid atom record");
      atoms.push_back({mol,kind,-1});
      if (kind!=3) molecules.insert(mol);
    }
    check(int(molecules.size())==stars,"molecule count differs");
    std::map<int,int> indices;
    for (int id : molecules) indices.emplace(id,indices.size());
    std::vector<int> representatives(stars,-1),valence(stars);
    int polymers=0;
    for (std::size_t i=0;i<atoms.size();++i) if (atoms[i].type!=3) {
      auto& atom=atoms[i];
      atom.star=indices.at(atom.molecule);
      representatives[atom.star]=i;
      valence[atom.star]+=atom.type==2;
      ++polymers;
    }
    check(std::all_of(valence.begin(),valence.end(),[&](int count){return count==f;}) &&
          bonds==uint64_t(polymers-stars),"permanent backbone size or functionality differs");
    std::vector<std::vector<int>> adjacency(n);
    for (uint64_t i=0;i<bonds;++i) {
      const int a=field<int32_t>(input)-1,b=field<int32_t>(input)-1;
      check(a>=0 && b>=0 && uint64_t(a)<n && uint64_t(b)<n && a!=b &&
            atoms[a].star>=0 && atoms[a].star==atoms[b].star,"invalid permanent bond");
      adjacency[a].push_back(b);
      adjacency[b].push_back(a);
    }
    const int arm_length=bonds/(stars*f);
    check(arm_length>0 && bonds==uint64_t(stars*f*arm_length),"inconsistent arm lengths");
    std::vector<int> branches(stars);
    for (std::size_t i=0;i<atoms.size();++i) if (atoms[i].star>=0) {
      const auto degree=adjacency[i].size();
      if (atoms[i].type==2) {
        check(degree==1,"sticker is not a permanent arm tip");
      } else if (degree==std::size_t(f) && f>2) {
        ++branches[atoms[i].star];
        representatives[atoms[i].star]=i;
      } else {
        check(degree==2,"permanent backbone contains an unexpected branch");
      }
    }
    if (f>2) check(std::all_of(branches.begin(),branches.end(),
                             [](int count){return count==1;}),"missing or duplicate branch point");
    std::vector<bool> visited(n);
    std::vector<int> depth(n);
    for (int first : representatives) {
      std::vector<int> queue{first};
      visited[first]=true;
      for (std::size_t i=0;i<queue.size();++i) for (int target : adjacency[queue[i]]) {
        if (visited[target]) continue;
        visited[target]=true;
        depth[target]=depth[queue[i]]+1;
        if (f>2 && atoms[target].type==2) {
          check(depth[target]==arm_length,"individual arm has wrong permanent length");
        }
        ordered.emplace_back(queue[i],target);
        queue.push_back(target);
      }
      check(int(queue.size())==1+f*arm_length,"invalid molecular bead count");
    }
    check(ordered.size()==bonds,"permanent backbone is disconnected, cyclic or duplicated");
    points.resize(n);
  }

  void read_frame(int64_t step,double time) {
    check(field<uint32_t>(input)==0x4652414d && field<int64_t>(input)==step &&
          std::abs(field<double>(input)-time)<=1e-8,"bead frame step/time join differs");
    std::vector<std::array<float,3>> coordinates(atoms.size());
    check(bool(input.read(reinterpret_cast<char*>(coordinates.data()),12*coordinates.size())),
          "truncated bead frame coordinates");
    for (std::size_t i=0;i<points.size();++i) for (int axis=0;axis<3;++axis) {
      points[i][axis]=coordinates[i][axis];
      check(std::isfinite(points[i][axis]),"nonfinite bead coordinate");
    }
  }
};

struct TopologyReader {
  std::ifstream input;
  std::string line;
  explicit TopologyReader(const fs::path& file):input(file) {
    check(bool(std::getline(input,line)) &&
          line=="# FRAME step time active_pairs; pairs: atom_i atom_j molecule_i molecule_j",
          "unexpected topology header");
  }
  std::vector<Pair> read_frame(int64_t step,const Beads& beads,int max_pairs,bool retain) {
    check(bool(std::getline(input,line)),"missing topology frame");
    std::istringstream parser(line);
    std::string tag,extra;
    int64_t actual;
    int pairs;
    double time;
    check(bool(parser>>tag>>actual>>time>>pairs) && !(parser>>extra) && tag=="FRAME" &&
          actual==step && std::abs(time-step*.01)<=1e-8 && pairs>=0 && pairs<=max_pairs,
          "invalid topology frame join or pair count");
    std::vector<Pair> result;
    std::vector<bool> occupied(retain ? beads.atoms.size() : 0);
    for (int i=0;i<pairs;++i) {
      check(bool(std::getline(input,line)),"truncated topology frame");
      if (!retain) {
        check(!line.empty() && line[0]>='0' && line[0]<='9',"invalid skipped topology row");
        continue;
      }
      std::istringstream row(line);
      int a,b,m,n;
      check(bool(row>>a>>b>>m>>n) && !(row>>extra) && a>=1 && a<b &&
            std::size_t(b)<=beads.atoms.size(),"malformed topology pair");
      --a;
      --b;
      check(beads.atoms[a].type==2 && beads.atoms[b].type==2 &&
            beads.atoms[a].molecule==m && beads.atoms[b].molecule==n &&
            !occupied[a] && !occupied[b],"invalid topology atom/molecule or valence");
      occupied[a]=occupied[b]=true;
      result.emplace_back(a,b);
    }
    return result;
  }
};

struct Moments {
  int n=0;
  double sum=0,square=0;
  void add(double value) {
    if (!std::isfinite(value)) return;
    ++n;
    sum+=value;
    square+=value*value;
  }
  double mean() const { return divide(sum,n); }
  double se() const {
    return n>1 ? std::sqrt(std::max(0.,square-sum*sum/n)/(n-1)/n) : NAN;
  }
};

struct DistributionPool {
  Distribution sums;
  std::map<std::string,int> exposures;
  void add(const Distribution& values) {
    std::set<std::string> present;
    for (const auto& [key,value] : values) {
      sums[key]+=value;
      present.insert(key.first);
    }
    for (const auto& name : present) ++exposures[name];
  }
  Distribution mean() const {
    auto output=sums;
    for (auto& [key,value] : output) value/=exposures.at(key.first);
    return output;
  }
};

inline Distribution difference(const Distribution& a,const Distribution& b) {
  std::set<std::string> kinds_a,kinds_b;
  for (const auto& [key,value] : a) kinds_a.insert(key.first);
  for (const auto& [key,value] : b) kinds_b.insert(key.first);
  Distribution result;
  for (const auto& [key,value] : a) if (kinds_b.count(key.first)) result[key]=value;
  for (const auto& [key,value] : b) if (kinds_a.count(key.first)) result[key]-=value;
  return result;
}

struct NullStats {
  std::array<Moments,metric_count> all,chains[2];
  DistributionPool distributions;
  int samples=0,proposals=0,moves=0,failures=0;
  std::array<int,2> chain_moves{};
  std::array<Moments,2> overlap;
  void add(const GraphStats& value,int chain) {
    ++samples;
    distributions.add(value.distribution);
    for (std::size_t i=0;i<value.values.size();++i) {
      all[i].add(value.values[i]);
      chains[chain][i].add(value.values[i]);
    }
  }
  double uncertainty(int i,bool is_b) const {
    if (!is_b) return all[i].se();
    // Two independent chains are the units for the conditional MC diagnostic.
    return std::abs(chains[0][i].mean()-chains[1][i].mean())/2;
  }
  bool precise(int index,bool is_b,double tolerance) const {
    if (!all[index].n) return true;
    const double limit=index==11 ? tolerance*std::max(1.,std::abs(all[index].mean())) : tolerance;
    return uncertainty(index,is_b)<=limit;
  }
};

uint64_t stream_seed(uint64_t seed,uint64_t step,uint64_t stream) {
  uint64_t state=seed+0x9e3779b97f4a7c15ULL*(step*8+stream+1);
  state=(state^(state>>30))*0xbf58476d1ce4e5b9ULL;
  state=(state^(state>>27))*0x94d049bb133111ebULL;
  return state^(state>>31);
}

struct Options {
  int draws,max_draws,rejection_limit,burn,spacing;
  double tolerance;
  uint64_t seed;
  bool audit_history;
};

struct Outputs {
  std::ofstream snapshots,nulls,components,joint,hist;
  gzFile lattice;
  std::map<std::pair<int,std::string>,DistributionPool> pools;
  std::map<std::array<int,4>,int64_t> joint_counts;

  explicit Outputs(const fs::path& root):snapshots(root/"snapshots.csv"),nulls(root/"null.csv"),
      components(root/"wrapping_components.csv"),joint(root/"joint.csv"),hist(root/"histograms.csv"),
      lattice(gzopen((root/"lattice.csv.gz").c_str(),"wb3")) {
    check(lattice!=nullptr,"cannot create compressed lattice output");
    snapshots << "step,time,block,stars,intra,inter,simple,largest_fraction,wrap_x,wrap_y,wrap_z,"
                 "wrap_any,wrap_xyz,max_rank,wrapping_fraction,wrapping_components,full_wrap_x,"
                 "full_wrap_y,full_wrap_z,full_wrap_any,full_wrap_xyz,full_max_rank,full_wrapping_fraction,"
                 "intrastar_winding_bonds,ambiguous_images,max_backbone,max_reversible,"
                 "nonwrap_clusters,nonwrap_stars,nonwrap_susceptibility";
    for (int k=0;k<=6;++k) snapshots << ",degree" << k << ",remaining" << k;
    for (const auto& name : metric_names) if (name!="largest_fraction") snapshots << ',' << name;
    snapshots << '\n';
    nulls << "step,block,model,metric,observed,null_mean,delta,mc_se,defined_draws,draws,"
             "requested_min,audit,attempted,accepted,failed,precision_unresolved,mixing_warning,"
             "first_chain_mean,second_chain_mean,first_chain_accepted,second_chain_accepted,"
             "first_initial_edge_overlap,second_initial_edge_overlap\n";
    components << "step,graph,component,stars,axes,rank,basis,x,y,z\n";
    write_lattice("step,atom_a,atom_b,molecule_a,molecule_b,nx,ny,nz,kind\n");
    joint << "block,F,b_inter,k,count\n";
    hist << "block,model,quantity,size,mean_probability,frames_defined\n";
    for (auto* stream : {&snapshots,&nulls,&components,&joint,&hist}) {
      stream->exceptions(std::ios::badbit|std::ios::failbit);
      *stream << std::setprecision(17);
    }
  }

  ~Outputs() { if (lattice) gzclose(lattice); }
  void write_lattice(const std::string& value) {
    check(gzwrite(lattice,value.data(),value.size())==int(value.size()),"lattice output write failed");
  }

  void finish() {
    const int status=gzclose(lattice);
    lattice=nullptr;
    check(status==Z_OK,"lattice output close failed");
    for (const auto& [key,count] : joint_counts) {
      joint << key[0] << ',' << key[1] << ',' << key[2] << ',' << key[3] << ',' << count << '\n';
    }
    for (const auto& [group,pool] : pools) for (const auto& [key,count] : pool.sums) {
      const int n=pool.exposures.at(key.first);
      hist << group.first << ',' << group.second << ',' << key.first << ',' << key.second
           << ',' << count/n << ',' << n << '\n';
    }
    for (auto* stream : {&snapshots,&nulls,&components,&joint,&hist}) stream->close();
  }
};

void spatial_summary(Outputs& output,int64_t step,const std::string& kind,
                     const Topology& topology,const std::vector<Winding>& winding) {
  int axes=0,rank=0,mass=0,count=0;
  for (std::size_t i=0;i<winding.size();++i) {
    const auto& cycle=winding[i];
    axes|=cycle.axes;
    rank=std::max(rank,cycle.rank());
    if (!cycle.rank()) continue;
    ++count;
    mass+=topology.sizes[i];
    for (int j=0;j<cycle.rank();++j) {
      const auto& vec=cycle.basis[j];
      output.components << step << ',' << kind << ',' << i << ',' << topology.sizes[i]
                        << ',' << cycle.axes << ',' << cycle.rank() << ',' << j
                        << ',' << vec[0] << ',' << vec[1] << ',' << vec[2] << '\n';
    }
  }
  auto& csv=output.snapshots;
  for (int axis=0;axis<3;++axis) csv << ',' << bool(axes&(1<<axis));
  csv << ',' << bool(axes) << ',' << (axes==7) << ',' << rank << ','
      << double(mass)/topology.g.n;
  if (kind=="inter") csv << ',' << count;
}

void null_models(Outputs& output,int64_t step,int block,bool audit,const Options& options,
                 const Graph& graph,const GraphStats& observed,const std::vector<int>& remaining,
                 int inter_count) {
  Rng rng_a(stream_seed(options.seed,step,0)),rng_first(stream_seed(options.seed,step,1)),
      rng_second(stream_seed(options.seed,step,2));
  EndpointSampler sampler(remaining,inter_count);
  std::vector<Pair> original,random_edges;
  for (auto [a,b,m] : graph.edges) original.emplace_back(a,b);
  SimpleChain first(original,graph.n),second(original,graph.n);
  const int e=original.size();
  const int initial=options.burn*e;
  NullStats a,b;
  b.proposals=initial*(audit ? 3 : 2);
  b.chain_moves={first.run(rng_first,initial),second.run(rng_second,initial*(audit ? 2 : 1))};
  b.moves=b.chain_moves[0]+b.chain_moves[1];
  for (int i=0;i<options.max_draws;++i) {
    if (sampler.draw(rng_a,options.rejection_limit,random_edges,a.proposals)) {
      check(int(random_edges.size())==inter_count,"null A lost bonds");
      auto network=make_network(graph.n,random_edges);
      for (int node=0;node<graph.n;++node) {
        int occupied=0;
        for (auto [neighbor,count] : network.neighbors[node]) occupied+=count;
        check(occupied<=remaining[node],"null A exceeded remaining functionality");
      }
      ++a.moves;
      a.add(graph_stats(network),i%2);
    } else {
      ++a.failures;
    }
    auto& chain=i%2 ? second : first;
    auto& rng=i%2 ? rng_second : rng_first;
    b.proposals+=options.spacing*e;
    const int accepted=chain.run(rng,options.spacing*e);
    b.moves+=accepted;
    b.chain_moves[i%2]+=accepted;
    int overlap=0;
    for (auto [x,y] : original) overlap+=chain.network().neighbors[x].count(y);
    b.overlap[i%2].add(divide(overlap,e));
    const auto result=graph_stats(chain.network());
    check(result.degrees==observed.degrees && int(chain.edges.size())==e,
          "null B changed degree sequence");
    b.add(result,i%2);
    if (i+1<options.draws || (i+1)%2) continue;
    if (!audit && a.samples>=options.draws) break;
    bool ok=a.samples>=options.draws && (e<2 || (b.chain_moves[0] && b.chain_moves[1]));
    for (int k=0;k<int(metric_names.size());++k) {
      ok=ok && a.precise(k,false,options.tolerance) && b.precise(k,true,options.tolerance);
    }
    if (ok) break;
  }
  for (bool is_b : {false,true}) {
    const auto& result=is_b ? b : a;
    const std::string model=is_b ? "B" : "A";
    const auto histogram=result.distributions.mean();
    output.pools[{block,model}].add(histogram);
    output.pools[{block,"observed_minus_"+model}].add(difference(observed.distribution,histogram));
    for (int k=0;k<int(metric_names.size());++k) {
      const auto& x=result.all[k];
      const bool mixing=is_b && e>=2 && (!b.chain_moves[0] || !b.chain_moves[1] ||
                                       (audit && !b.precise(k,true,options.tolerance)));
      output.nulls << step << ',' << block << ',' << model << ',' << metric_names[k] << ','
                   << observed.values[k] << ',' << x.mean() << ',' << observed.values[k]-x.mean()
                   << ',' << result.uncertainty(k,is_b) << ',' << x.n << ',' << result.samples
                   << ',' << options.draws << ',' << audit << ',' << result.proposals << ','
                   << result.moves << ',' << result.failures << ','
                   << (!result.precise(k,is_b,options.tolerance) || result.failures) << ','
                   << mixing << ',' << result.chains[0][k].mean() << ','
                   << result.chains[1][k].mean() << ',' << result.chain_moves[0] << ','
                   << result.chain_moves[1] << ',' << result.overlap[0].mean() << ','
                   << result.overlap[1].mean() << '\n';
    }
  }
}

void sample(Outputs& output,const Beads& beads,const std::vector<Pair>& pairs,int n,int f,
            int64_t step,int block,bool audit,const Options& options) {
  double max_backbone=0,max_reversible=0;
  const auto offsets=backbone_images(beads.points,beads.box,beads.ordered,max_backbone);
  Network network(n);
  std::vector<int> intra(n),inter(n),remaining(n);
  std::vector<SpatialEdge> external,internal;
  std::ostringstream lattice;
  for (auto [a,b] : pairs) {
    const int first=beads.atoms[a].star,second=beads.atoms[b].star;
    double length=0;
    const auto raw=minimum_translation(beads.points[a],beads.points[b],beads.box,length);
    max_reversible=std::max(max_reversible,length);
    const auto step_image=add(add(raw,offsets[a]),offsets[b],-1);
    if (first==second) {
      ++intra[first];
      if (nonzero(step_image)) internal.push_back({first,second,step_image});
    } else {
      ++inter[first];
      ++inter[second];
      network.add_edge(first,second);
      external.push_back({first,second,step_image});
    }
    lattice << step << ',' << a+1 << ',' << b+1 << ',' << beads.atoms[a].molecule
            << ',' << beads.atoms[b].molecule << ',' << step_image[0] << ','
            << step_image[1] << ',' << step_image[2] << ','
            << (first==second ? "intra" : "inter") << '\n';
  }
  output.write_lattice(lattice.str());
  const Graph graph(network);
  const Topology topology(graph);
  auto observed=graph_stats(network,graph,topology);
  std::array<int,7> degrees{},capacities{};
  for (int i=0;i<n;++i) {
    remaining[i]=f-2*intra[i];
    check(remaining[i]>=inter[i] && inter[i]>=observed.degrees[i],"invalid joint valence");
    ++degrees.at(observed.degrees[i]);
    ++capacities.at(remaining[i]);
    ++output.joint_counts[{block,remaining[i],inter[i],observed.degrees[i]}];
  }
  const auto winding=windings(topology,external);
  auto full=winding;
  for (const auto& self : internal) full[topology.component[self.a]].insert(self.translation);
  auto& csv=output.snapshots;
  csv << step << ',' << step*.01 << ',' << block << ',' << n << ','
      << std::accumulate(intra.begin(),intra.end(),0) << ',' << external.size() << ','
      << graph.edges.size() << ',' << observed.values[0];
  spatial_summary(output,step,"inter",topology,winding);
  spatial_summary(output,step,"full",topology,full);
  csv << ',' << internal.size() << ",0," << max_backbone << ',' << max_reversible;
  Counts nonwrapping,nonwrapping_without_largest,all_components,full_nonwrapping;
  for (int i=0;i<int(topology.sizes.size());++i) {
    ++all_components[topology.sizes[i]];
    if (!winding[i].axes) {
      ++nonwrapping[topology.sizes[i]];
      if (i!=topology.largest) ++nonwrapping_without_largest[topology.sizes[i]];
    }
    if (!full[i].axes) ++full_nonwrapping[topology.sizes[i]];
  }
  int nonwrap_count=0,nonwrap_mass=0;
  double nonwrap_square=0;
  for (auto [size,num] : nonwrapping) {
    nonwrap_count+=num;
    nonwrap_mass+=num*size;
    nonwrap_square+=double(num)*size*size;
  }
  csv << ',' << nonwrap_count << ',' << nonwrap_mass << ',' << divide(nonwrap_square,nonwrap_mass);
  for (int k=0;k<=6;++k) csv << ',' << degrees[k] << ',' << capacities[k];
  for (std::size_t i=1;i<metric_names.size();++i) csv << ',' << observed.values[i];
  csv << '\n';
  for (const auto& [name,counts] : std::map<std::string,Counts>{
       {"nonwrap",nonwrapping},{"nonwrap_without_largest",nonwrapping_without_largest},
       {"all_clusters",all_components},{"full_nonwrap",full_nonwrapping}}) {
    distribution(observed.distribution,name+"_number",counts);
    distribution(observed.distribution,name+"_star",counts,true);
  }
  output.pools[{block,"observed"}].add(observed.distribution);
  null_models(output,step,block,audit,options,graph,observed,remaining,external.size());
}

int main(int argc,char** argv) try {
  check(argc==15,"usage: scan beads topology start end stars f draws max_draws rejection burn "
                 "spacing tolerance seed audit (writes in cwd)");
  int64_t start=std::stoll(argv[3]),end=std::stoll(argv[4]);
  const int n=std::stoi(argv[5]), f=std::stoi(argv[6]);
  const Options options{std::stoi(argv[7]),std::stoi(argv[8]),std::stoi(argv[9]),
                        std::stoi(argv[10]),std::stoi(argv[11]),std::stod(argv[12]),
                        std::stoull(argv[13]),std::stoi(argv[14])!=0};
  check(end>start && (end-start)%bead_stride==0 && n>0 && f>=3 && f<=6 &&
        options.draws>=4 && options.draws%2==0 && options.max_draws>=options.draws &&
        options.max_draws%2==0 && options.rejection_limit>0 && options.burn>0 &&
        options.spacing>0 && options.tolerance>0,"invalid scan configuration");
  Beads beads(argv[1],n,f);
  TopologyReader topology(argv[2]);
  Outputs output(fs::current_path());
  const int count=(end-start)/bead_stride;
  int matched=0;
  for (int64_t step=start+topology_stride;step<=end;step+=topology_stride) {
    try {
      const bool join=(step-start)%bead_stride==0;
      const auto pairs=topology.read_frame(step,beads,n*f/2,join);
      if (!join) continue;
      beads.read_frame(step,step*.01);
      const bool audit=options.audit_history && (matched==0 || matched==count/2 || matched+1==count);
      sample(output,beads,pairs,n,f,step,matched*blocks/count,audit,options);
      ++matched;
      if (audit || matched%100==0) std::cerr << "matched " << matched << '/' << count << '\n';
    } catch (const std::exception& error) {
      throw std::runtime_error("step "+std::to_string(step)+": "+error.what());
    }
  }
  check(matched==count && beads.input.peek()==EOF && topology.input.peek()==EOF,
        "extra or missing trajectory frames");
  output.finish();
  return 0;
} catch (const std::exception& error) {
  std::cerr << error.what() << '\n';
  return 1;
}
