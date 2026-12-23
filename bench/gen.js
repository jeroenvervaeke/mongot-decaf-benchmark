// Fills fz.text with TEXT_DOCS small text documents and fz.vec with VEC_DOCS normalised
// 768-dimensional vectors. The generator has a fixed seed, so every round loads the same data.
// The runner prepends the definitions of TEXT_DOCS and VEC_DOCS.
// mulberry32: a 32-bit generator in exact integer arithmetic. (A textbook LCG on JavaScript
// numbers loses precision once the product passes 2^53 and then repeats after about 10,000 draws.)
let seed = 12345;
const rnd = () => {
  seed = (seed + 0x6d2b79f5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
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
// Every document must be distinct: a weak generator once repeated the same few thousand.
const seenText = new Set(), seenVec = new Set();
batches(d.text, TEXT_DOCS, 10000, (i) => { const doc = text(i); seenText.add(doc.title + "|" + doc.body); return doc; });
batches(d.vec, VEC_DOCS, 1000, (i) => { const doc = vec(i); seenVec.add(doc.v.slice(0, 4).join(",")); return doc; });
if (seenText.size !== TEXT_DOCS || seenVec.size !== VEC_DOCS) {
  throw new Error(`duplicate documents: ${seenText.size} distinct of ${TEXT_DOCS} text, ${seenVec.size} of ${VEC_DOCS} vectors`);
}
print(JSON.stringify({text: d.text.countDocuments(), vec: d.vec.countDocuments(), distinct_text: seenText.size, distinct_vec: seenVec.size}));
