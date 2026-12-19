import os
from math import gcd, isqrt

def prime(n):
  if n % 2 == 0:
    return n == 2
  d = n - 1
  s = (d & -d).bit_length() - 1
  d >>= s
  for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
    a %= n
    if a == 0:
      continue
    x = pow(a, d, n)
    if x == 1 or x == n - 1:
      continue
    for _ in range(s - 1):
      x = x * x % n
      if x == n - 1:
        break
    else:
      return False
  return True

def rho(ns, max_r, c=1):
  mod = 1
  for n in ns:
    mod *= n
  y = 2; r = 1; q = 1; got = {}
  left = set(range(len(ns)))
  while left and r <= max_r:
    x = y
    for _ in range(r):
      y = (y * y + c) % mod
    k = 0
    while k < r and left:
      for _ in range(min(128, r - k)):
        y = (y * y + c) % mod
        q = q * (x - y) % mod
      g = gcd(q, mod)
      if g > 1:
        ok = False
        for i in list(left):
          d = gcd(g, ns[i])
          if 1 < d < ns[i]:
            got[i] = d; left.discard(i); ok = True
        if not left or not ok:
          return got
        mod = 1
        for i in left:
          mod *= ns[i]
        x %= mod; y %= mod; q = 1
      k += 128
    r *= 2
  return got

def solve(nums):
  mk = bytearray(b"\x01") * 7001
  mk[0:2] = b"\x00\x00"
  for i in range(2, 84):
    if mk[i]:
      mk[i * i::i] = b"\x00" * len(mk[i * i::i])
  ps = [i for i in range(2, 7001) if mk[i]]
  prim = 1
  for p in ps:
    prim *= p
  done = {}; work = []
  def add(m, fac, n):
    if m == 1:
      t = 1
      for p, e in fac.items():
        t *= (p ** (e + 1) - 1) // (p - 1)
      done[n] = t
    elif prime(m):
      fac[m] = fac.get(m, 0) + 1
      add(1, fac, n)
    else:
      r = isqrt(m)
      if r * r == m:
        add(r, fac, n); add(r, fac, n)
      else:
        work.append((m, fac, n))
  for n in nums:
    if n in done:
      continue
    done[n] = None; fac = {}; m = n
    g = gcd(prim, m)
    if g > 1:
      for p in ps:
        if p * p > m or g == 1:
          break
        if g % p == 0:
          while m % p == 0:
            fac[p] = fac.get(p, 0) + 1; m //= p
          g //= p
    add(m, fac, n)
  while work:
    rest = []
    while work:
      m, fac, n = work.pop()
      d = rho([m], 32).get(0)
      if d is None:
        rest.append((m, fac, n))
      else:
        add(d, fac, n); add(m // d, fac, n)
    if not rest:
      break
    rest.sort(key=lambda it: it[0])
    for i in range(0, len(rest), 6):
      part = rest[i:i + 6]
      got = rho([m for m, _, _ in part], 1 << 22)
      for j, (m, fac, n) in enumerate(part):
        d = got.get(j); c = 2
        while d is None:
          d = rho([m], 1 << 22, c).get(0); c += 1
        add(d, fac, n); add(m // d, fac, n)
  return [done[n] for n in nums]

src = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
dst = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
name = os.listdir(src)[0]
with open(os.path.join(src, name)) as f:
  nums = list(map(int, f.read().split()))[1:]
lines = [str(v) for v in solve(nums)]
os.makedirs(dst, exist_ok=True)
out = os.path.join(dst, name.rsplit(".", 1)[0] + ".out")
with open(out, "w") as f:
  f.write("\n".join(lines) + "\n")
