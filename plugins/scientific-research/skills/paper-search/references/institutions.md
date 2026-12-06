# Institution identities and eligibility

University entries are identity hints, not an eligibility whitelist or ranking cache. Look up the latest verifiable QS World University Rankings overall edition for each search run. Any university can qualify with verified rank ≤ 200, including universities absent below.

Entries typed `company` or `research institute` are the retained non-university allowlist. Adding a university identity does not expand that allowlist.

| Country/Region | University/Company | Type |
| --- | --- | --- |
| USA | Massachusetts Institute of Technology (MIT) | university |
| USA | Stanford University | university |
| USA | Harvard University | university |
| USA | California Institute of Technology (Caltech) | university |
| USA | University of Pennsylvania (UPenn) | university |
| USA | Cornell University | university |
| USA | University of Chicago | university |
| USA | University of California, Berkeley | university |
| USA | Princeton University | university |
| USA | Columbia University | university |
| USA | University of California, Los Angeles (UCLA) | university |
| USA | University of Michigan-Ann Arbor | university |
| USA | Carnegie Mellon University | university |
| USA | New York University (NYU) | university |
| USA | University of Texas at Austin | university |
| USA | University of Illinois Urbana-Champaign (UIUC) | university |
| USA | University of California, San Diego (UCSD) | university |
| USA | University of Washington | university |
| USA | Purdue University | university |
| USA | Georgia Institute of Technology | university |
| USA | University of Southern California (USC) | university |
| USA | University of North Carolina at Chapel Hill (UNC) | university |
| USA | Michigan State University | university |
| USA | EleutherAI [research institute] | research institute |
| UK | Imperial College London | university |
| UK | University of Oxford | university |
| UK | University of Cambridge | university |
| UK | University College London (UCL) | university |
| UK | The University of Edinburgh | university |
| UK | Apollo Research [research institute] | research institute |
| Switzerland | ETH Zurich | university |
| Switzerland | EPFL | university |
| Singapore | National University of Singapore (NUS) | university |
| Singapore | Nanyang Technological University (NTU Singapore) | university |
| Hong Kong | The University of Hong Kong (HKU) | university |
| Hong Kong | The Chinese University of Hong Kong (CUHK) | university |
| Hong Kong | The Hong Kong University of Science and Technology (HKUST) | university |
| Mainland China | Peking University | university |
| Mainland China | Tsinghua University | university |
| Mainland China | Fudan University | university |
| Mainland China | Shanghai Jiao Tong University | university |
| Mainland China | Zhejiang University | university |
| Mainland China | University of Science and Technology of China | university |
| Mainland China | Nanjing University | university |
| Mainland China | South China University of Technology | university |
| Mainland China | Beijing Institute of Technology | university |
| Mainland China | Huazhong University of Science and Technology | university |
| Mainland China | Renmin University of China | university |
| Macau | University of Macau | university |
| UK | University of Liverpool | university |
| Mainland China | University of Chinese Academy of Sciences (UCAS) | university |
| Germany | Technical University of Munich | university |
| Germany | Ludwig-Maximilians-Universität München (LMU) | university |
| Germany | Eberhard Karls Universität Tübingen | university |
| Germany | Technical University of Darmstadt | university |
| Germany | Max Planck Institute [research institute] | research institute |
| Canada | McGill University | university |
| Canada | University of Toronto | university |
| Canada | Université de Montréal | university |
| Canada | Mila [research institute, a collaboration of McGill and Université de Montréal] | research institute |
| France | Université PSL [includes ENS Paris] | university |
| France | INRIA [research institute] | research institute |
| Poland | IDEAS NCBR [research institute] | research institute |
| South Korea | Seoul National University | university |
| South Korea | KAIST | university |
| Japan | The University of Tokyo | university |
| Japan | Kyoto University | university |
| Taiwan | National Taiwan University (NTU) | university |
| Taiwan | National Tsing Hua University (NTHU) | university |
| Taiwan | National Yang Ming Chiao Tung University (NYCU) | university |
| Netherlands | University of Amsterdam | university |
| Australia | The University of Sydney | university |
| Australia | Australian National University (ANU) | university |
| Australia | Monash University | university |
| USA | Google DeepMind / Google Research | company |
| USA | Meta AI (FAIR) | company |
| USA | Microsoft Research | company |
| USA | OpenAI | company |
| USA | Anthropic | company |
| USA | NVIDIA Research | company |
| USA | Amazon Science | company |
| USA | Apple Machine Learning Research | company |
| USA | Adobe Research | company |
| Mainland China | ByteDance | company |
| Mainland China | Alibaba DAMO Academy | company |
| Mainland China | Tencent AI Lab | company |

## QS lookup and evidence

1. Confirm the latest available overall edition on [QS](https://www.topuniversities.com/world-university-rankings). Use this edition throughout the run, not the paper's publication year.
2. Look up each university on the official ranking table or university profile. Confirm the campus and canonical institution. A subject, regional, MBA, or sustainability rank is not the overall rank.
3. Store the edition, retrieval date, canonical name, rank, and official source. A table entry or prior-run evidence is insufficient without rechecking the current edition. The CLI validates the evidence shape and calculates the threshold; it does not fetch QS or independently certify that an edition is latest.
4. Ranks 1–200 and ties at 200 pass. A band wholly above 200 fails. A band crossing 200, missing rank, blocked page, or unresolved identity is `unknown`. Keep unresolved papers pending. A university explicitly confirmed as unranked cannot satisfy G4, but do not confuse a failed lookup with being unranked.

Current-run JSON for `match.py --qs` (values below are a format example, not a reusable ranking cache):

```json
{
  "ranking": "QS World University Rankings",
  "edition": 2027,
  "checked_on": "2026-12-06",
  "edition_source": "https://www.topuniversities.com/world-university-rankings",
  "institutions": [
    {
      "name": "University of Science and Technology of China",
      "rank": "=134",
      "source": "https://www.topuniversities.com/universities/university-science-technology-china"
    }
  ]
}
```

## Identity and alias rules

- Check every affiliation from the identified paper. Any qualifying affiliation satisfies G4. Company matching stays at company level, e.g. Tencent Youtu Lab → Tencent.
- Match canonical names with `match.py`; resolve unmatched departments/labs through explicit institutional sources. Separate universities, affiliated institutes, partner companies, and similarly named campuses. A shared author or email suffix is not proof of identical identity.
- Add verified aliases to `aliases.json` under the exact table name. Its `sources` entries preserve the paper and institutional evidence. Table names and parenthesized abbreviations already generate aliases; do not duplicate them.
- Keep ambiguous bare acronyms unresolved. In particular, `NTU` and `UM` do not identify a unique university. Use the complete name from the paper or a documented mapping for that paper.
- After resolving a missing alias, use the verified canonical name for the current decision. An alias defect must not force a paper to fail while waiting for a plugin release.

### Evidence added from the 2023–2026 diffusion audit

| Canonical name / alias | Evidence and disambiguation |
|---|---|
| University of Science and Technology of China / USTC | [D²iT first page](https://arxiv.org/pdf/2504.09454), [QS name and acronym](https://www.topuniversities.com/universities/university-science-technology-china). Distinct from UCAS. |
| Nanjing University / NJU | [DiP first page](https://arxiv.org/pdf/2511.18822), [university's acronym statement](https://www.nju.edu.cn/en/About/Message_from_the_Leadership.htm). Exclude Nanjing University of Science and Technology and Nanjing University of Aeronautics and Astronautics. |
| South China University of Technology / SCUT | [TCD first page](https://arxiv.org/pdf/2402.19159), [official history](https://www.scut.edu.cn/en/wbout/list.htm). Identity only; check QS separately. |
| Beijing Institute of Technology / BIT | [TCD first page](https://arxiv.org/pdf/2402.19159), [official institutional page](https://xjjg.bit.edu.cn/en/About/index.htm). Identity only. |
| Huazhong University of Science & Technology | [DiG first page](https://arxiv.org/pdf/2405.18428), [QS canonical name](https://www.topuniversities.com/universities/huazhong-university-science-technology). Preserve `&` spelling as an alias. |
| Renmin University of China | [LLaDA first page](https://arxiv.org/pdf/2502.09992), [QS profile](https://www.topuniversities.com/universities/renmin-peoples-university-china). Identity does not grant eligibility. |
| University of Macau / Universidade de Macau | [T2I-Adapter first page](https://arxiv.org/pdf/2302.08453), [official name guide](https://www.um.edu.mo/wp-content/uploads/2021/02/University-of-Macau-Brand-Guidelines.pdf). Do not add the ambiguous bare `UM`. |
| University of Liverpool | [QS official profile](https://www.topuniversities.com/universities/university-liverpool). Additional lookup coverage; not a demonstrated paper-level false negative. |

## Report missing aliases

When a search discovers a verified institution alias absent from the identity data, file an issue at [scientific-research](https://github.com/jaaaackieLai/scientific-research/issues). This is part of the requested search workflow.

- Search existing open and closed issues first. Reuse a matching issue link; batch related new aliases into one issue per run.
- Include the raw alias, canonical institution, paper URL and page, institutional identity evidence, QS edition/source where relevant, and observed matching result. Distinguish alias coverage from policy exclusions. Do not report an already-covered automatic alias as missing.
- Use a title such as `paper-search: missing institution aliases (USTC, NJU)`. Include only public research evidence. Do not change the installed plugin cache during a search; use canonical names locally and leave the evidence for maintainers.
- If authentication or permissions prevent submission, return the complete issue draft and explain that it was not filed. Report the actual issue URL only after creation succeeds.
