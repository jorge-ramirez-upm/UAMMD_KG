#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <limits>
#include <map>
#include <numeric>
#include <random>
#include <set>
#include <stdexcept>
#include <string>
#include <tuple>
#include <unordered_map>
#include <utility>
#include <vector>

using Image = std::array<int64_t,3>;
using Point = std::array<double,3>;
using Pair = std::pair<int,int>;
using Rng = std::mt19937_64;

inline void check(bool valid,const std::string& message) {
  if (!valid) throw std::runtime_error(message);
}
inline Image add(Image a,Image b,int sign=1) {
  for (int k=0;k<3;++k) a[k]+=sign*b[k];
  return a;
}
inline bool nonzero(Image value) { return value!=Image{}; }

struct Network {
  int stars;
  std::vector<std::unordered_map<int,int>> neighbors;
  explicit Network(int n):stars(n),neighbors(n) {}
  void add_edge(int a,int b) {
    check(a>=0 && a<stars && b>=0 && b<stars && a!=b,"invalid network edge");
    ++neighbors[a][b];
    ++neighbors[b][a];
  }
};

// Reuse the published sparse graph, low-link DFS, component label and 2-core code.
inline int root(const std::vector<int>& parents,int node) {
  while (parents[node]!=node) node=parents[node];
  return node;
}
#include "../network_topology/GRAPH.txt"

struct Winding {
  int axes=0;
  std::vector<Image> basis;
  void insert(Image value) {
    for (int k=0;k<3;++k) if (value[k]) axes|=1<<k;
    if (!nonzero(value) || basis.size()==3) return;
    if (basis.empty()) {
      basis.push_back(value);
      return;
    }
    const auto cross=[](Image a,Image b) {
      return std::array<__int128,3>{
        __int128(a[1])*b[2]-__int128(a[2])*b[1],
        __int128(a[2])*b[0]-__int128(a[0])*b[2],
        __int128(a[0])*b[1]-__int128(a[1])*b[0]};
    };
    if (basis.size()==1) {
      if (cross(basis[0],value)!=std::array<__int128,3>{}) basis.push_back(value);
    } else {
      const auto normal=cross(basis[0],basis[1]);
      if (normal[0]*value[0]+normal[1]*value[1]+normal[2]*value[2]) basis.push_back(value);
    }
  }
  int rank() const { return basis.size(); }
};

struct SpatialEdge { int a,b; Image translation; };

inline std::vector<Winding> windings(const Topology& topology,
                                     const std::vector<SpatialEdge>& edges) {
  std::vector<std::vector<std::pair<int,Image>>> graph(topology.g.n);
  for (const auto& edge : edges) {
    graph[edge.a].push_back({edge.b,edge.translation});
    if (edge.a!=edge.b) graph[edge.b].push_back({edge.a,add({},edge.translation,-1)});
  }
  std::vector<Image> images(graph.size());
  std::vector<bool> visited(graph.size());
  std::vector<Winding> result(topology.sizes.size());
  for (std::size_t first=0;first<graph.size();++first) {
    if (visited[first]) continue;
    std::vector<int> queue{int(first)};
    visited[first]=true;
    int count=0;
    for (std::size_t i=0;i<queue.size();++i) {
      const int a=queue[i];
      ++count;
      for (const auto& [b,step] : graph[a]) {
        check(topology.component[a]==topology.component[b],"winding/graph component mismatch");
        const auto candidate=add(images[a],step);
        if (!visited[b]) {
          visited[b]=true;
          images[b]=candidate;
          queue.push_back(b);
        } else {
          result[topology.component[a]].insert(add(candidate,images[b],-1));
        }
      }
    }
    check(count==topology.sizes[topology.component[first]],"spatial multigraph lost connectivity");
  }
  return result;
}

inline Image minimum_translation(const Point& a,const Point& b,const Point& box,double& length) {
  Image result{};
  double norm=0;
  for (int axis=0;axis<3;++axis) {
    const double ratio=(b[axis]-a[axis])/box[axis];
    check(std::isfinite(ratio) && std::abs(ratio)<1e8,"nonfinite or excessive coordinate image");
    const double closest=std::round(ratio);
    check(std::abs(std::abs(ratio-closest)-.5)>1e-7,"ambiguous half-box displacement");
    result[axis]=-int64_t(closest);
    const double delta=(ratio-closest)*box[axis];
    norm+=delta*delta;
  }
  length=std::sqrt(norm);
  check(length>0 && length<1.5,"reconstructed bond violates FENE bound");
  return result;
}

inline std::vector<Image> backbone_images(const std::vector<Point>& points,const Point& box,
                                          const std::vector<Pair>& ordered,double& maximum) {
  std::vector<Image> offsets(points.size());
  maximum=0;
  for (auto [parent,child] : ordered) {
    double length=0;
    const auto step=minimum_translation(points[parent],points[child],box,length);
    offsets[child]=add(offsets[parent],step);
    maximum=std::max(maximum,length);
  }
  return offsets;
}

inline Pair ordered_pair(int a,int b) { return {std::min(a,b),std::max(a,b)}; }

class EndpointSampler {
 public:
  EndpointSampler(const std::vector<int>& capacity,int pairs):pairs_(pairs) {
    int feasible=0;
    for (std::size_t i=0;i<capacity.size();++i) {
      check(capacity[i]>=0,"negative remaining functionality");
      sites_.insert(sites_.end(),capacity[i],int(i));
      feasible+=std::min(capacity[i],pairs);
    }
    check(pairs>=0 && feasible>=2*pairs,"infeasible loop-free endpoint matching");
  }
  bool draw(Rng& rng,int limit,std::vector<Pair>& edges,int& attempts) {
    for (int trial=0;trial<limit;++trial) {
      ++attempts;
      edges.clear();
      for (int i=0;i<2*pairs_;i+=2) {
        for (int j=i;j<i+2;++j) {
          const int chosen=std::uniform_int_distribution<int>(j,sites_.size()-1)(rng);
          std::swap(sites_[j],sites_[chosen]);
        }
        if (sites_[i]==sites_[i+1]) break;
        edges.push_back(ordered_pair(sites_[i],sites_[i+1]));
      }
      if (int(edges.size())==pairs_) return true;
    }
    edges.clear();
    return false;
  }
 private:
  int pairs_;
  std::vector<int> sites_;
};

class SimpleChain {
 public:
  explicit SimpleChain(const std::vector<Pair>& start,int n):edges(start),adj_(n) {
    for (auto [a,b] : edges) {
      check(a<b && adj_.neighbors[a].count(b)==0,"null B requires a simple start");
      adj_.add_edge(a,b);
    }
  }
  int run(Rng& rng,int proposals) {
    int moves=0;
    if (edges.size()<2) return 0;
    std::uniform_int_distribution<int> pick(0,edges.size()-1);
    for (int i=0;i<proposals;++i) {
      if (!(rng()&1)) continue;
      const int first=pick(rng),second=pick(rng);
      if (first==second) continue;
      auto [a,b]=edges[first];
      auto [c,d]=edges[second];
      if (a==c || a==d || b==c || b==d) continue;
      if (rng()&1) std::swap(c,d);
      if (adj_.neighbors[a].count(c) || adj_.neighbors[b].count(d)) continue;
      adj_.neighbors[a].erase(b);
      adj_.neighbors[b].erase(a);
      adj_.neighbors[c].erase(d);
      adj_.neighbors[d].erase(c);
      adj_.add_edge(a,c);
      adj_.add_edge(b,d);
      edges[first]=ordered_pair(a,c);
      edges[second]=ordered_pair(b,d);
      ++moves;
    }
    return moves;
  }
  const Network& network() const { return adj_; }
  std::vector<Pair> edges;
 private:
  Network adj_;
};

inline Network make_network(int stars,const std::vector<Pair>& edges) {
  Network network(stars);
  for (auto [a,b] : edges) network.add_edge(a,b);
  return network;
}

using Distribution = std::map<std::pair<std::string,int>,double>;
using Counts = std::map<int,int>;

inline void distribution(Distribution& output,const std::string& name,
                         const Counts& counts,bool star_weight=false) {
  int total=0;
  for (auto [value,count] : counts) total+=count*(star_weight ? value : 1);
  if (!total) return;
  for (auto [value,count] : counts) {
    output[{name,value}]=double(count)*(star_weight ? value : 1)/total;
  }
}

inline constexpr int metric_count=12;
inline const std::array<std::string,metric_count> metric_names={
  "largest_fraction","assortativity","clustering","transitivity","bridge_fraction",
  "articulation_fraction","core2","core3","core4","core5","core6","finite_susceptibility"};
using Metrics = std::array<double,metric_count>;
struct GraphStats { Metrics values; Distribution distribution; std::vector<int> degrees; };

inline GraphStats graph_stats(const Network& network,const Graph& graph,const Topology& topology) {
  GraphStats result{};
  result.degrees.resize(graph.n);
  Counts degree,multiplicity,core,finite;
  double clustering=0;
  int closed=0,wedges=0;
  for (int a=0;a<graph.n;++a) {
    const auto& neighbors=graph.adj[a];
    const int k=neighbors.size();
    result.degrees[a]=k;
    ++degree[k];
    int local=0;
    for (int i=0;i<k;++i) for (int j=i+1;j<k;++j) {
      local+=network.neighbors[neighbors[i].first].count(neighbors[j].first);
    }
    closed+=local;
    const int possible=k*(k-1)/2;
    wedges+=possible;
    if (possible) clustering+=double(local)/possible;
  }
  check(closed%3==0,"triangle accounting differs");
  double deg_sum=0,deg_square=0,deg_product=0;
  for (auto [a,b,m] : graph.edges) {
    const double x=result.degrees[a],y=result.degrees[b];
    deg_sum+=x+y;
    deg_square+=x*x+y*y;
    deg_product+=x*y;
    ++multiplicity[m];
  }
  const double e=graph.edges.size(),mu=divide(deg_sum,2*e);
  const double variation=divide(deg_square,2*e)-mu*mu;
  const double assort=variation>1e-12 ? (divide(deg_product,e)-mu*mu)/variation : NAN;
  int mass=0,square=0;
  for (std::size_t i=0;i<topology.sizes.size();++i) {
    if (i==std::size_t(topology.largest)) continue;
    const int s=topology.sizes[i];
    ++finite[s];
    mass+=s;
    square+=s*s;
  }
  result.values={double(topology.sizes[topology.largest])/graph.n,assort,clustering/graph.n,
    divide(closed,wedges),
    divide(std::accumulate(topology.bridge.begin(),topology.bridge.end(),0),e),
    double(std::accumulate(topology.articulation.begin(),topology.articulation.end(),0))/graph.n,
    double(std::accumulate(topology.core.begin(),topology.core.end(),0))/graph.n,
    0,0,0,0,divide(square,mass)};
  // Same k-core peeling convention as R7c.
  const int maximum=*std::max_element(result.degrees.begin(),result.degrees.end());
  for (int k=3;k<=std::min(6,maximum);++k) {
    std::vector<int> left=result.degrees,queue;
    std::vector<bool> removed(graph.n);
    for (int a=0;a<graph.n;++a) if (left[a]<k) {
      removed[a]=true;
      queue.push_back(a);
    }
    for (std::size_t j=0;j<queue.size();++j) {
      for (auto [b,edge] : graph.adj[queue[j]]) if (!removed[b] && --left[b]<k) {
        removed[b]=true;
        queue.push_back(b);
      }
    }
    result.values[k+4]=double(graph.n-queue.size())/graph.n;
  }
  distribution(result.distribution,"degree",degree);
  distribution(result.distribution,"pair_multiplicity",multiplicity);
  distribution(result.distribution,"finite_number",finite);
  distribution(result.distribution,"finite_star",finite,true);
  return result;
}

inline GraphStats graph_stats(const Network& network) {
  const Graph graph(network);
  const Topology topology(graph);
  return graph_stats(network,graph,topology);
}
