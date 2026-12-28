#pragma once
#include "bdd.hpp"
struct Event {
  W addr, dat;
  bool wr;
};
struct Model {
  Arch in, out;
  B path = 1;
  vector<Event> log;
  W next;
  int variants = 1;
  vector<string> args;
  W rd(W addr) {
    W v = symword(6 + log.size());
    log.push_back({addr, v, false});
    return v;
  }
  void write(W addr, W data) { log.push_back({addr, data, true}); }
  void alu(string op, W m) {
    auto &r = out;
    auto a = r.a;
    if (op == "Bit") {
      r.z = (a & m).eq(0);
      r.v = m[6];
      r.n = m[7];
      return;
    }
    if (op == "Ldx") {
      r.x = m;
      r.nz(m);
      return;
    }
    if (op == "Ldy") {
      r.y = m;
      r.nz(m);
      return;
    }
    if (op == "Cmp" || op == "Cpx" || op == "Cpy") {
      W val = op == "Cmp" ? a : op == "Cpx" ? r.x : r.y;
      r.c = val.ge(m);
      r.nz((val - m).low());
      return;
    }
    if (op == "Adc" || op == "Sbc") {
      bool sub = op == "Sbc";
      auto p = sub ? (m ^ 255) : m;
      auto b = a.add(p, r.c);
      W lo = (a & 15).add(p & 15, r.c);
      W adj = sub ? choose(lo[4], lo, (lo + 10).low(4))
                  : choose(lo.ge(10), (lo + 6).low(4) | 16, lo);
      W raw = (a & 240) + (p & 240) + adj;
      W dec = sub ? choose(raw[8], raw, raw + 160)
                  : choose(raw.ge(160), raw + 96, raw);
      W tmp = sub ? b : choose(r.d, raw, b);
      r.v = both(diff(a[7], p[7]) ^ 1, diff(tmp[7], a[7]));
      r.nz(b.low());
      r.n = tmp[7];
      r.c = sub ? b[8] : ite(r.d, dec.ge(256), b[8]);
      r.a = choose(r.d, dec, b).low();
      return;
    }
    if (op == "Ora")
      r.a = a | m;
    else if (op == "And")
      r.a = a & m;
    else if (op == "Eor")
      r.a = a ^ m;
    else if (op == "Lda")
      r.a = m;
    else {
      cerr << op << endl;
      abort();
    }
    r.nz(r.a);
  }
  W modify(string op, W m) {
    auto &r = out;
    W v;
    if (op == "Asl" || op == "Rol") {
      v = (m << 1).low() | bitword(op == "Rol" ? r.c : 0);
      r.c = m[7];
    } else if (op == "Lsr" || op == "Ror") {
      v = (m >> 1) | (bitword(op == "Ror" ? r.c : 0) << 7);
      r.c = m[0];
    } else {
      assert(op == "Inc" || op == "Dec");
      v = (m + (op == "Inc" ? 1 : 255)).low();
    }
    r.nz(v);
    return v;
  }
  void implied(string op) {
    auto &r = out;
    if (op == "Nop")
      return;
    if (op == "Clc")
      r.c = 0;
    else if (op == "Sec")
      r.c = 1;
    else if (op == "Cld")
      r.d = 0;
    else if (op == "Sed")
      r.d = 1;
    else if (op == "Sei")
      r.i = 1;
    else if (op == "Cli")
      r.i = 0;
    else if (op == "Clv")
      r.v = 0;
    else if (op == "Tsx") {
      r.x = r.s;
      r.nz(r.s);
    } else if (op == "Txs")
      r.s = r.x;
    else if (op == "Tax" || op == "Tay") {
      if (op == "Tax")
        r.x = r.a;
      else
        r.y = r.a;
      r.nz(r.a);
    } else if (op == "Txa" || op == "Tya") {
      r.a = op == "Txa" ? r.x : r.y;
      r.nz(r.a);
    } else if (op == "Inx" || op == "Dex") {
      r.x = (r.x + (op == "Inx" ? 1 : 255)).low();
      r.nz(r.x);
    } else if (op == "Iny" || op == "Dey") {
      r.y = (r.y + (op == "Iny" ? 1 : 255)).low();
      r.nz(r.y);
    } else {
      cerr << "unknown " << op << endl;
      abort();
    }
  }
  // NV1BDIZC: bit 5 and B are pushed as 1 by PHP and BRK.
  W status(const Arch &c) {
    W p = 48;
    p[0] = c.c;
    p[1] = c.z;
    p[2] = c.i;
    p[3] = c.d;
    p[6] = c.v;
    p[7] = c.n;
    return p;
  }
  void with_status(W p) {
    auto &r = out;
    r.c = p[0];
    r.z = p[1];
    r.i = p[2];
    r.d = p[3];
    r.v = p[6];
    r.n = p[7];
  }
  W stack(W s) { return s.low() | 256; }
  Model(string kind, int variant = 0) : out(in) {
    string tok;
    istringstream iss(kind);
    while (getline(iss, tok, '_'))
      args.push_back(tok);
    string cls = args[0], op = args.size() > 1 ? args[1] : "",
           mode = args.size() > 2 ? args[2] : "";
    auto pc = in.pc;
    auto &r = out;
    auto m = rd(pc);
    next = pc + 1;
    if (cls == "OneByte") {
      next = pc;
      implied(op);
    } else if (cls == "ModifyA") {
      next = pc;
      r.a = modify(op, r.a);
    } else if (cls == "ReadImm")
      alu(op, m);
    else if (cls == "Jmp") {
      next = word(m, rd(next));
    } else if (cls == "JmpInd") {
      W at = word(m, rd(next));
      W l = rd(at);
      W second = word((at + 1).low(), at >> 8);
      next = word(l, rd(second));
    } else if (cls == "Pha" || cls == "Php") {
      next = pc;
      write(stack(in.s), cls == "Pha" ? in.a : status(in));
      r.s = (in.s + 255).low();
    } else if (cls == "Pla" || cls == "Plp") {
      next = pc;
      rd(stack(in.s));
      r.s = (in.s + 1).low();
      W v = rd(stack(r.s));
      if (cls == "Pla") {
        r.a = v;
        r.nz(v);
      } else
        with_status(v);
    } else if (cls == "Rti") {
      rd(stack(in.s));
      W p = rd(stack(in.s + 1));
      W l = rd(stack(in.s + 2));
      W h = rd(stack(in.s + 3));
      r.s = (in.s + 3).low();
      with_status(p);
      next = word(l, h);
    } else if (cls == "Brk") {
      W ret = pc + 1;
      write(stack(in.s), ret >> 8);
      write(stack(in.s + 255), ret.low());
      write(stack(in.s + 254), status(in));
      W l = rd(W(0xFFFE));
      W h = rd(W(0xFFFF));
      r.s = (in.s + 253).low();
      r.i = 1;
      next = word(l, h);
    } else if (cls == "Jsr") {
      rd(in.s | 256);
      write(in.s | 256, next >> 8);
      write((in.s - 1).low() | 256, next.low());
      r.s = (in.s - 2).low();
      next = word(m, rd(next));
    } else if (cls == "Rts") {
      rd(in.s | 256);
      W l = rd((in.s + 1).low() | 256);
      r.s = (in.s + 2).low();
      W h = rd(r.s | 256);
      W back = word(l, h);
      rd(back);
      next = back + 1;
    } else if (cls == "Branch") {
      variants = 3;
      B take = op == "Bpl"   ? r.n ^ 1
               : op == "Bmi" ? r.n
               : op == "Bcs" ? r.c
               : op == "Bcc" ? r.c ^ 1
               : op == "Beq" ? r.z
               : op == "Bne" ? r.z ^ 1
               : op == "Bvs" ? r.v
               : op == "Bvc" ? r.v ^ 1
                             : 22;
      assert(take <= 1 || op == "Bpl" || op == "Bmi" || op == "Bcs" ||
             op == "Bcc" || op == "Beq" || op == "Bne" || op == "Bvs" ||
             op == "Bvc");
      W to = next + word(m, choose(m[7], 255, 0));
      B same = (next >> 8).eq(to >> 8);
      path =
          variant == 0 ? take ^ 1 : both(take, variant == 1 ? same : same ^ 1);
      if (variant) {
        rd(next);
        if (variant == 2)
          rd(word(to, next >> 8));
        next = to;
      }
    } else {
      W addr = m;
      if (mode == "ZpX" || mode == "ZpY") {
        rd(m);
        addr = (m + (mode == "ZpX" ? in.x : in.y)).low();
      } else if (mode == "IndX") {
        rd(m);
        W at = (m + in.x).low();
        W l = rd(at);
        W h = rd((at + 1).low());
        addr = word(l, h);
      } else if (mode != "Zp") {
        W base;
        if (mode == "IndY") {
          W lo = rd(m);
          W h = rd((m + 1).low());
          base = word(lo, h);
        } else {
          W h = rd(next);
          base = word(m, h);
          next = pc + 2;
        }
        addr = base;
        if (mode != "Abs") {
          assert(mode == "AbsX" || mode == "AbsY" || mode == "IndY");
          W idx = mode == "AbsX" ? r.x : r.y;
          addr = base + idx;
          if (cls == "ReadMem") {
            variants = 2;
            path = (base >> 8).eq(addr >> 8) ^ variant;
          }
          if (variant || cls != "ReadMem")
            rd(word(addr, base >> 8));
        }
      }
      if (cls == "ReadMem")
        alu(op, rd(addr));
      else if (cls == "ModifyMem") {
        W v = rd(addr);
        write(addr, v);
        write(addr, modify(op, v));
      } else {
        assert(cls == "Store");
        write(addr, op == "RegA" ? r.a : op == "RegX" ? r.x : r.y);
      }
    }
    r.pc = next + 1;
    assert(path != 0);
  }
};
