// Small two-layer maze router for gen_plug.py. g++ -O2 -o plug_router plug_router.cpp
// Input (stdin): see gen_plug.py route(). Output: S net x1 y1 x2 y2 layer width / V net x y
#include <bits/stdc++.h>
using namespace std;
struct Item{int rect;double a,b,c,d,r;int lay,net,tht;};           // rect: centre, half sizes; else capsule
struct Seg{int net;double x1,y1,x2,y2;int l;double w;}; struct Via{int net;double x,y;};
double X0,Y0,R=.1;int NX,NY,NN,tries;vector<Item> it;vector<Item> edge,novia,block;vector<double> W;
const double CL=.205,VR=.3;
static double dist(const Item&t,double x,double y){
  if(t.rect)return hypot(max(fabs(x-t.a)-t.c,0.),max(fabs(y-t.b)-t.d,0.));
  double dx=t.c-t.a,dy=t.d-t.b,q=dx*dx+dy*dy,u=q>0?min(1.,max(0.,((x-t.a)*dx+(y-t.b)*dy)/q)):0;
  return hypot(x-t.a-u*dx,y-t.b-u*dy)-t.r;}
template<class F>void around(const Item&t,double m,F f){
  double x0=t.rect?t.a-t.c:min(t.a,t.c)-t.r,x1=t.rect?t.a+t.c:max(t.a,t.c)+t.r,y0=t.rect?t.b-t.d:min(t.b,t.d)-t.r,y1=t.rect?t.b+t.d:max(t.b,t.d)+t.r;
  int i0=max(0,(int)((x0-m-X0)/R)),i1=min(NX-1,(int)((x1+m-X0)/R)+1),j0=max(0,(int)((y0-m-Y0)/R)),j1=min(NY-1,(int)((y1+m-Y0)/R)+1);
  for(int i=i0;i<=i1;i++)for(int j=j0;j<=j1;j++){double d=dist(t,X0+i*R,Y0+j*R);if(d<m)f(i*NY+j,d);}}
int main(){ios::sync_with_stdio(0);int ni,ne,nv,nb;cin>>X0>>Y0>>NX>>NY>>NN>>tries;W.resize(NN);for(auto&w:W)cin>>w;
  auto rd=[&](vector<Item>&v,int n){v.resize(n);for(auto&t:v)cin>>t.rect>>t.a>>t.b>>t.c>>t.d>>t.r>>t.lay>>t.net>>t.tht;};
  cin>>ni;rd(it,ni);cin>>ne;rd(edge,ne);cin>>nv;rd(novia,nv);cin>>nb;rd(block,nb);
  int N=NX*NY;vector<vector<char>>F0(NN),V0(NN);vector<vector<vector<int>>>cl(NN);vector<vector<char>>own(NN);
  auto pad=[&](vector<char>&f,vector<char>&v,const Item&t,double w){ // obstacle of another net
    double c=t.tht==2?.315:CL;around(t,c+w/2+1e-6,[&](int k,double){for(int l=0;l<2;l++)if(t.lay>>l&1)f[l*N+k]=0;});around(t,c+VR,[&](int k,double){v[k]=0;});};
  for(int n=0;n<NN;n++){vector<char>f(2*N,1),v(N,1),o(N,0);double w=W[n];
    for(auto&e:edge){around(e,.315+w/2,[&](int k,double){f[k]=f[N+k]=0;});around(e,.315+VR,[&](int k,double){v[k]=0;});}
    for(auto&t:it)if(t.net!=n)pad(f,v,t,w);else around(t,.12+VR,[&](int k,double){if(t.tht!=2)v[k]=0;});
    for(auto&t:novia)around(t,VR,[&](int k,double){v[k]=0;});
    for(auto&t:block)if(t.net!=n)around(t,w/2,[&](int k,double){for(int l=0;l<2;l++)if(t.lay>>l&1)f[l*N+k]=0;v[k]=0;});
    // clusters of copper that already touch
    vector<int>id;for(int i=0;i<(int)it.size();i++)if(it[i].net==n)id.push_back(i);
    vector<int>p(id.size());iota(p.begin(),p.end(),0);function<int(int)>fd=[&](int a){return p[a]==a?a:p[a]=fd(p[a]);};
    unordered_map<int,int>who;vector<vector<int>>cells(id.size());
    for(int q=0;q<(int)id.size();q++){auto&t=it[id[q]];around(t,.02,[&](int k,double){for(int l=0;l<2;l++)if(t.lay>>l&1){int c=l*N+k;auto r=who.find(c);if(r==who.end())who[c]=q;else p[fd(q)]=fd(r->second);}});
      // start and target cells: near the middle of pads, on the line of tracks
      for(double m=-t.r*.9;;m+=.1){Item u=t;bool got=0;if(t.rect){u.c=u.d=.16;around(u,.01,[&](int k,double){for(int l=0;l<2;l++)if(t.lay>>l&1)cells[q].push_back(l*N+k);});break;}
        around(t,.0,[&](int k,double d){if(d<m+.05){got=1;for(int l=0;l<2;l++)if(t.lay>>l&1)cells[q].push_back(l*N+k);}});if(got||m>.3)break;}
      if(t.tht==1)around(t,.0,[&](int k,double d){if(d<-.25)o[k]=1;});}
    map<int,vector<int>>g;for(int q=0;q<(int)id.size();q++)for(int c:cells[q])g[fd(q)].push_back(c),f[c]=1;
    for(auto&x:g)cl[n].push_back(x.second);F0[n]=f;V0[n]=v;own[n]=o;}
  // Rip-up and retry: a track may cross others at a price; the crossed ones are then pulled and routed again.
  struct Path{int net;vector<int>c;vector<Seg>s;vector<Via>v;};list<Path>all;
  vector<float>D(2*N),hist(2*N,0);vector<int>P(2*N),st(2*N,0);int stamp=0;
  const int dx[8]={1,-1,0,0,1,1,-1,-1},dy[8]={0,0,1,-1,1,-1,1,-1};
  auto xy=[&](int c){int k=c%N;return make_pair(X0+k/NY*R,Y0+k%NY*R);};
  auto parts=[&](int n){vector<vector<int>>g=cl[n];for(auto&p:all)if(p.net==n)g.push_back(p.c);   // separate pieces of a net
    vector<int>p(g.size());iota(p.begin(),p.end(),0);function<int(int)>fd=[&](int a){return p[a]==a?a:p[a]=fd(p[a]);};
    unordered_map<int,int>w;for(int q=0;q<(int)g.size();q++)for(int c:g[q]){auto r=w.emplace(c,q);if(!r.second)p[fd(q)]=fd(r.first->second);}
    map<int,vector<int>>m;for(int q=0;q<(int)g.size();q++){auto&t=m[fd(q)];t.insert(t.end(),g[q].begin(),g[q].end());}
    vector<vector<int>>o;for(auto&x:m)o.push_back(x.second);return o;};
  auto item=[](const Seg&s){return Item{0,s.x1,s.y1,s.x2,s.y2,s.w/2,1<<s.l,0,0};};auto vit=[](const Via&q){return Item{0,q.x,q.y,q.x,q.y,VR,3,0,0};};
  double total=0;
  auto connect=[&](int n,bool hard)->int{ // joins one piece to another: 0 nothing to do, 1 done, -1 impossible
    auto g=parts(n);if(g.size()<2)return 0;double w=W[n];vector<char>f=F0[n],v=V0[n],sf(2*N,1),sv(N,1);
    for(auto&p:all)if(p.net!=n){for(auto&s:p.s)pad(sf,sv,item(s),w);for(auto&q:p.v)pad(sf,sv,vit(q),w);}
      else for(auto&q:p.v)around(vit(q),VR+.3,[&](int k,double){v[k]=0;});
    for(auto&x:g)for(int c:x)f[c]=1;
    int src=0;for(int q=1;q<(int)g.size();q++)if(g[q].size()<g[src].size())src=q;stamp++;
    vector<char>G(2*N,0);for(int q=0;q<(int)g.size();q++)if(q!=src)for(int c:g[q])G[c]=1;
    priority_queue<pair<float,int>,vector<pair<float,int>>,greater<>>Q;for(int c:g[src]){st[c]=stamp;D[c]=0;P[c]=-1;Q.push({0,c});}int hit=-1;
    auto rel=[&](int u,float d,int from){if(st[u]!=stamp||d<D[u]-1e-5){st[u]=stamp;D[u]=d;P[u]=from;Q.push({d,u});}};
    while(!Q.empty()){auto[d,c]=Q.top();Q.pop();if(d>D[c]+1e-5)continue;if(G[c]){hit=c;break;}
      int l=c/N,k=c%N,i=k/NY,j=k%NY,pd=-1;if(P[c]>=0&&P[c]/N==l){int pk=P[c]%N;int a=i-pk/NY,b=j-pk%NY;for(int q=0;q<8;q++)if(dx[q]==a&&dy[q]==b)pd=q;}
      for(int q=0;q<8;q++){int a=i+dx[q],b=j+dy[q];if(a<0||b<0||a>=NX||b>=NY)continue;int u=l*N+a*NY+b;if(!f[u]||(hard&&!sf[u]))continue;
        float cc=q<4?1:1.4142;if(pd>=0&&pd!=q){int dot=dx[pd]*dx[q]+dy[pd]*dy[q];cc+=dot>0?.8:4;}if(!sf[u])cc+=6+hist[u];rel(u,d+cc,c);}
      int u=(1-l)*N+k;if(f[u]&&!(hard&&!sf[u])){if(own[n][k])rel(u,d+.1,c);else if(v[k]&&!(hard&&!sv[k]))rel(u,d+28+(sv[k]?0:60+5*hist[u]),c);}}
    if(hit<0)return -1;
    vector<int>pa;for(int c=hit;c>=0;c=P[c])pa.push_back(c);total+=D[hit];
    Path p;p.net=n;p.c=pa;int s=0;
    for(int q=1;q<(int)pa.size();q++){if(pa[q]/N!=pa[q-1]/N){int k=pa[q]%N;auto z=xy(pa[q]);if(!own[n][k])p.v.push_back({n,z.first,z.second});s=q;continue;}
      bool end=q+1==(int)pa.size()||pa[q+1]/N!=pa[q]/N||(pa[q+1]-pa[q])!=(pa[q]-pa[q-1]);if(end){auto a=xy(pa[s]),b=xy(pa[q]);p.s.push_back({n,a.first,a.second,b.first,b.second,pa[q]/N,w});s=q;}}
    for(int c:pa)if(!sf[c])around(Item{0,xy(c).first,xy(c).second,xy(c).first,xy(c).second,0,3,0,0},.25,[&](int k,double){hist[c/N*N+k]+=.6;});
    if(!hard)for(auto it2=all.begin();it2!=all.end();){bool hitp=false;if(it2->net!=n){ // pull every track that is now too close
        vector<char>&ff=sf,&vv=sv;(void)ff;(void)vv;
        auto sd=[&](const Item&a,const Item&b){if(!(a.lay&b.lay))return 9.;double m=9;for(int q=0;q<2;q++){const Item&x=q?a:b,&y=q?b:a;m=min({m,dist(x,y.a,y.b)-y.r,dist(x,y.c,y.d)-y.r});}
          double L=hypot(a.c-a.a,a.d-a.b);int z=max(1,(int)(L/.05));for(int q=0;q<=z;q++)m=min(m,dist(b,a.a+(a.c-a.a)*q/z,a.b+(a.d-a.b)*q/z)-a.r);return m;};
        vector<Item>A,B;for(auto&x:p.s)A.push_back(item(x));for(auto&x:p.v)A.push_back(vit(x));for(auto&x:it2->s)B.push_back(item(x));for(auto&x:it2->v)B.push_back(vit(x));
        for(auto&a:A){for(auto&b:B)if(sd(a,b)<CL-.002){hitp=true;break;}if(hitp)break;}}
      if(hitp)it2=all.erase(it2);else ++it2;}
    all.push_back(p);return 1;};
  vector<int>ord;for(int n=0;n<NN;n++)if(cl[n].size()>1)ord.push_back(n);
  stable_sort(ord.begin(),ord.end(),[&](int a,int b){return W[a]>W[b];});
  int left=1,step=0;for(;step<tries*100&&left;step++){left=0;for(int n:ord){int r=connect(n,false);if(r<0){cerr<<"FAILED: no way at all for net "<<n<<"\n";return 1;}left+=r;}
    if(step%10==0)cerr<<"round "<<step<<" open "<<left<<"\n";}
  if(left){cerr<<"FAILED: "<<left<<" still crossing after "<<step<<" rounds\n";return 1;}
  for(int T=0;T<3;T++)for(int n:ord){auto keep=all;all.remove_if([&](const Path&p){return p.net==n;});   // tidy: each net again, no crossing
    auto len=[&]{double t=0;for(auto&p:all)if(p.net==n){for(auto&s:p.s)t+=hypot(s.x1-s.x2,s.y1-s.y2)*10;t+=28*p.v.size();}return t;};
    int r;while((r=connect(n,true))>0);double now=len();if(r<0){all=keep;continue;}auto fresh=all;all=keep;if(now<len())all=fresh;}
  int nv2=0;for(auto&p:all)nv2+=p.v.size();cerr<<"done in "<<step<<" rounds, vias "<<nv2<<"\n";
  cout<<fixed<<setprecision(2);for(auto&p:all){for(auto&s:p.s)cout<<"S "<<s.net<<" "<<s.x1<<" "<<s.y1<<" "<<s.x2<<" "<<s.y2<<" "<<s.l<<" "<<s.w<<"\n";for(auto&v:p.v)cout<<"V "<<v.net<<" "<<v.x<<" "<<v.y<<"\n";}}
