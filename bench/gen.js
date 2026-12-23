// Fills fz.text with TEXT_DOCS small text documents and fz.vec with VEC_DOCS normalised
// 768-dimensional vectors. The generator has a fixed seed, so every round loads the same data.
// The runner prepends the definitions of TEXT_DOCS and VEC_DOCS.
let seed = 12345;
const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
// Word frequencies are skewed: low word numbers are much more common than high ones.
const VOCAB = 5000;
const word = () => { const r = Math.floor(Math.pow(rnd(), 2.5) * VOCAB); return "w" + r.toString(36) + ["", "ing", "ed", "s"][r % 4]; };
const words = (n) => Array.from({length: n}, word).join(" ");
const d = db.getSiblingDB("fz");
d.text.drop(); d.vec.drop();
const batches = (coll, total, size, make) => {
  for (let start = 0; start < total; start += size) {
    const docs = [];
    for (let i = start; i < Math.min(total, start + size); i++) docs.push(make(i));
    coll.insertMany(docs, {ordered: false});
  }
};
const text = (i) => ({_id: i, title: words(3), body: words(12), category: "c" + String(1 + Math.floor(rnd() * 50)).padStart(2, "0"),
  year: 1950 + Math.floor(rnd() * 75), published: new Date(1e12 + Math.floor(rnd() * 7e11)), rating: rnd() * 10});
const vec = (i) => {
  const v = Array.from({length: 768}, () => rnd() * 2 - 1);
  const n = Math.sqrt(v.reduce((s, x) => s + x * x, 0));
  return {_id: i, v: v.map((x) => x / n), cat: Math.floor(rnd() * 10)};
};
batches(d.text, TEXT_DOCS, 10000, text);
batches(d.vec, VEC_DOCS, 1000, vec);
print(JSON.stringify({text: d.text.countDocuments(), vec: d.vec.countDocuments()}));
