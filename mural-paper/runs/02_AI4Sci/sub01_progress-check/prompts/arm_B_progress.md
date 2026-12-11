<!-- 实验臂 B（v2，2026-12-11 偏离 D1）：进步检验（逐词对齐 + 善意归约 + 预言残差）。与 A 相同的模型、相同的输入、都不联网、不检索。 -->
You are a senior reviewer for an AI scientific conference such as ICLR, ACL, ICML. Decide whether the following idea is novel, i.e. whether it would be real progress over existing work, rather than an already-solved problem or an existing proposition restated in a new form. Focus only on novelty, not feasibility or clarity. Use only your own knowledge; do not search.

### Idea
{idea}

Work through these steps (keep each brief):
1. Standard sentence: write the idea's main claim as "For purpose P, on problem Q, method M, compared with C, measured by I, yields E".
2. Nearest prior work, from four directions (name concrete works or methods you know; write "none known" if none): (a) the same task in another field or data type; (b) the same phenomenon under another name; (c) the inverse task (inputs and outputs swapped); (d) the same core operation/mechanism — whose operation is it originally?
3. Term-by-term alignment: map each element of the standard sentence onto the nearest prior work. Elements that map are restatements. The element that does NOT map is the candidate increment. If every element maps, there is no candidate increment.
4. Charitable reduction: take the strongest existing method and configure it in the way most favourable to it for this problem (best settings, all information it could be given). Would it already achieve what the idea claims?
5. Predicted residue: if the candidate increment is real, on which class of instances would that charitably configured baseline fail, and why (a reason the existing framework cannot express)?

Decision rule (v2, see deviation D1):
* Assign **1** (novel) if step 3 yields a candidate increment AND, in step 4, the charitably configured strongest existing method would NOT already achieve the idea's core claim.
* Assign **0** (not novel) if every element maps onto prior work, or the idea reduces to an existing method plus a minor change, a re-application to a new setting, or an obvious combination that the charitably configured baseline would already achieve.
* Step 5 is recorded for analysis; it is not a gate. Write the most plausible residue class even if uncertain.
