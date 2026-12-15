# Branch decisions

Keep one append-only `decisions.md` beside each plan. Use a heading like `## B2-v1` so another plan can link to `decisions.md#b2-v1`. Write in the user's language.

```md
## B<n>-v<revision>

- Date and status | YYYY-MM-DD · proposed or decided · who made the choice
- Plan | link to plan.md · D ID · branch change · original prediction and criteria
- Evidence | data and run IDs · matched control → branch · change, uncertainty and limits
- Hypothesis | supported, contradicted or inconclusive · why, under which conditions
- Action | adopt, reject or retest · deciding evidence or trade-off · next step
- Revision | prior entry link and what changed, if any
```

Read the branch history before appending. Reuse the same entry for unchanged evidence and status. Append the next revision for new evidence, confirmation or a changed choice. Link back instead of copying unchanged evidence. The latest **decided** entry stands until another decision replaces it. Surface any newer **proposed** entry separately. If the user chooses differently from the recommendation, preserve both and the user's reason.

When several branches answer one planning question, end the update with a short conclusion for that D ID. Link the relevant revisions, state which direction to pursue and identify what remains open.

## Example with synthetic runs

The user delegated the decision under D1. The plan tests six layers (B1) and eight layers (B2) against four. The same validation split, training budget and latency protocol apply throughout.

```md
# 編碼器深度的實驗分支決策

## B1-v1

- 2026-12-10 · decided · 使用者授權依 D1 判定
- [計畫](plan.md) D1 · B1 預測六層會提高驗證準確率。三個種子各須提高至少 1 個百分點，延遲須 ≤ 12 ms。
- [結果](runs.csv) · 種子 1、2、3。四層 c1–c3 為 80.0%、80.2%、79.8%。六層 a1–a3 為 81.2%、81.3%、81.1%。延遲從 9 ms 增至 11 ms。
- 假設獲得支持。三次各提高 1.2、1.1、1.3 個百分點。
- 採用六層。六層符合兩項條件。下一輪以六層為基準。

## B2-v1

- 2026-12-10 · decided · 使用者授權依 D1 判定
- [計畫](plan.md) D1 · B2 預測八層會提高驗證準確率。採用條件同 [B1-v1](#b1-v1)。
- [結果](runs.csv) · 八層 b1、b2 為 81.5%、81.8%。相較 c1、c2，各提高 1.5、1.6 個百分點。缺少 b3 和延遲。
- 證據不足。前兩次符合預測，第三次尚未完成。
- 補實驗。只補種子 3 和相同環境的延遲。若兩項都達標，再考慮採用。

## B2-v2

- 2026-12-12 · decided · 使用者授權依 D1 判定
- [B2-v1](#b2-v1) 的 D1 假設和採用條件不變。
- [補測結果](follow-up.csv) · b3 為 81.2%，比 c3 提高 1.4 個百分點。延遲從 9 ms 增至 15 ms。
- 假設獲得支持。三次各提高 1.5、1.6、1.4 個百分點。
- 不採用八層。延遲超出上限 3 ms。下一輪保留六層。若延遲預算放寬，再評估八層。
- 本次補測提供了先前缺少的延遲，因此改判。

**D1 結論**　[六層](#b1-v1)符合準確率與延遲條件。[八層](#b2-v2)的延遲超出上限。下一輪採用六層。
```
