#include "graph.hpp"

#include <cassert>

int main() {
  const Network tree=make_network(4,{{0,1},{1,2},{1,3}});
  const Graph g(tree);
  const Topology topology(g);
  assert(topology.sizes==std::vector<int>{4});
  assert(std::accumulate(topology.bridge.begin(),topology.bridge.end(),0)==3);
  assert(topology.articulation[1]);
  assert(std::accumulate(topology.core.begin(),topology.core.end(),0)==0);
  // A bond crossing the boundary of the primary cell need not close a cycle.
  assert(!windings(topology,{{0,1,{1,0,0}},{1,2,{}},{1,3,{}}})[0].axes);

  const Network multigraph=make_network(3,{{0,1},{0,1},{0,1},{1,2},{1,2}});
  const Graph g2(multigraph);
  const Topology t2(g2);
  std::vector<SpatialEdge> edges{{0,1,{}},{1,2,{}},{0,1,{1,1,1}}};
  auto w=windings(t2,edges)[0];
  assert(w.rank()==1 && w.axes==7);
  edges.push_back({1,2,{0,1,0}});
  assert(windings(t2,edges)[0].rank()==2);
  edges.push_back({0,1,{0,0,1}});
  assert(windings(t2,edges)[0].rank()==3);
  // Gauge-transform the reference image of each molecule.
  const std::array<Image,3> offset{{{3,4,0},{-1,2,1},{2,2,-1}}};
  for (auto& edge : edges) {
    edge.translation=add(add(edge.translation,offset[edge.a]),offset[edge.b],-1);
  }
  assert(windings(t2,edges)[0].rank()==3);
  auto internal=windings(t2,{{0,1,{}},{1,2,{}},{2,2,{0,0,1}}})[0];
  assert(internal.rank()==1 && internal.axes==4);

  const Point box{10,10,10};
  const std::vector<Point> positions{{4.8,0,0},{-4.8,0,0},{-4.1,0,0}};
  double longest=0;
  auto images=backbone_images(positions,box,{{0,1},{1,2}},longest);
  assert((images[2]==Image{1,0,0}) && std::abs(longest-.7)<1e-12);
  bool rejected=false;
  try {
    minimum_translation({0,0,0},{5,0,0},box,longest);
  } catch (const std::runtime_error&) { rejected=true; }
  assert(rejected);

  // With labelled capacities [2,1,1] and one pair, the allowed matchings
  // have exact star-pair probabilities (2/5,2/5,1/5).
  EndpointSampler sampler({2,1,1},1),repeat({2,1,1},1);
  Rng r(9773),copy(9773);
  std::map<Pair,int> frequencies;
  for (int i=0;i<20000;++i) {
    std::vector<Pair> a,b;
    int first=0,second=0;
    assert(sampler.draw(r,100,a,first) && repeat.draw(copy,100,b,second));
    assert(a==b && first==second && a[0].first!=a[0].second);
    ++frequencies[a[0]];
  }
  assert(std::abs(frequencies[{0,1}]/20000.-.4)<.02);
  assert(std::abs(frequencies[{0,2}]/20000.-.4)<.02);
  assert(std::abs(frequencies[{1,2}]/20000.-.2)<.02);

  // Four labeled degree-two vertices have three simple realizations.
  const std::vector<Pair> ring{{0,1},{0,3},{1,2},{2,3}};
  SimpleChain chain(ring,5),same(ring,5);
  const auto wanted=graph_stats(chain.network()).degrees;
  Rng s(456),t(456);
  std::map<std::vector<Pair>,int> counts;
  for (int i=0;i<12000;++i) {
    assert(chain.run(s,20)==same.run(t,20));
    assert(chain.edges==same.edges);
    assert(graph_stats(chain.network()).degrees==wanted);
    auto edges=chain.edges;
    std::sort(edges.begin(),edges.end());
    assert(std::adjacent_find(edges.begin(),edges.end())==edges.end());
    ++counts[edges];
  }
  assert(counts.size()==3);
  for (const auto& [state,count] : counts) assert(std::abs(count/12000.-1./3)<.03);
  SimpleChain frozen({{0,1},{0,2},{0,3}},4);
  assert(frozen.run(s,100)==0);
}
