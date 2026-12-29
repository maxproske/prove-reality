// Emit all symbolic paths for the checked instruction driver.
#include "step.hpp"
int main(int c, char **v) {
  map<int, string> kind;
  ifstream data("ops");
  int a, b;
  string s;
  while (data >> a >> b >> s)
    if (b)
      kind[a] = s;
  int only = c > 1 ? strtol(v[1], 0, 0) : -1;
  vector<string> out;
  for (auto &[op, name] : kind) {
    if (only >= 0 && op != only)
      continue;
    int vs = 1;
    for (int k = 0; k < vs; k++) {
      dd.reset();
      Model m(name, k);
      vs = m.variants;
      map<int, B> is;
      B valid = 0;
      for (auto &[x, n] : kind) {
        B r = 1;
        for (int i = 7; i >= 0; i--)
          r = both(r, dd.var(6 + i) ^ ((x >> i & 1) ^ 1));
        is[x] = r;
        valid = either(valid, r);
      }
      B care2 = both(m.path, valid);
      auto st = m.in.pack(), af = m.out.pack();
      W op2 = m.next + 1;
      vector<B> val;
      for (int i = 0; i < 8; i++)
        val.push_back(dd.var(6 + i));
      ostringstream o;
      o << op << ' ' << k << ' ' << dd.nodes.size() - 1;
      for (size_t i = 1; i < dd.nodes.size(); i++)
        o << ' ' << dd.nodes[i].var << ' ' << dd.nodes[i].lo << ' '
          << dd.nodes[i].hi;
      o << ' ' << m.path << ' ' << care2;
      for (B x : st)
        o << ' ' << x;
      o << ' ' << m.log.size();
      for (auto &e : m.log) {
        for (int i = 0; i < 16; i++)
          o << ' ' << e.addr[i];
        o << ' ' << e.wr;
        for (int i = 0; i < 8; i++)
          o << ' ' << e.dat[i];
      }
      for (int i = 0; i < 16; i++)
        o << ' ' << m.next[i];
      for (int i = 0; i < 16; i++)
        o << ' ' << op2[i];
      for (B x : af)
        o << ' ' << x;
      for (B x : val)
        o << ' ' << x;
      o << ' ' << is.size();
      for (auto &[x, r] : is)
        o << ' ' << x << ' ' << r;
      out.push_back(o.str());
    }
  }
  cout << out.size();
  for (auto &x : out)
    cout << '\n' << x;
  cout << endl;
}
