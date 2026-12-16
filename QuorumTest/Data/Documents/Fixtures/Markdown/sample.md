# Rich Text in Quorum

Quorum reads **three** kinds of files: *Markdown*, Word and Pages. Code such as `output "hi"` stays code, and [links](https://quorumlanguage.com "Quorum") stay links.

## Lists

- Markdown
- Word, with **bold *and italic* words**
  1. Headings
  2. Lists
- Pages

3. Starts at three
4. Goes on

- [x] Read the plan
- [ ] Build it

## Quotes, code and pictures

> Quoted text
> on two lines.

```quorum
output "Hello"
```

![A chart of sales rising each month](chart.png)

---

| Format | Reads | Writes |
|:-------|:-----:|-------:|
| Markdown | yes | yes |
| Word | yes | yes |

A footnote reference[^note] and H~2~O ~~old~~ text.

[^note]: The footnote's text.

Signs: a < b & c > d, and "quotes" in [a link](page.html?a=1&b=2 "Say \"hi\"").
