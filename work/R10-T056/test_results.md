# Fixture Test Results: R10-T056

This document records the inputs, expected results, actual results, and evaluation status for every test fixture evaluated by `tools/course_checks/r10-t056.py`.

---

## 1. Focused Offline Fixtures (`work/R10-T056/`)

### Fixture 1: Valid freeCodeCamp Entry
- **Fixture ID**: `fixture_01_valid_freecodecamp`
- **File**: `work/R10-T056/fixture_01_valid_freecodecamp.md`
- **Input**:
  ```markdown
  * [freeCodeCamp](https://chinese.freecodecamp.org)
  ```
- **Expected Result**:
  - `is_valid`: `True`
  - `title`: `freeCodeCamp`
  - `url`: `https://chinese.freecodecamp.org`
  - `extra`: `None`
  - `errors`: `[]`
- **Actual Result**:
  - `is_valid`: `True`
  - `title`: `freeCodeCamp`
  - `url`: `https://chinese.freecodecamp.org`
  - `extra`: `None`
  - `errors`: `[]`
- **Status**: **PASS**

---

### Fixture 2: Valid Microsoft Generative AI .NET Entry
- **Fixture ID**: `fixture_02_valid_generative_ai_dotnet`
- **File**: `work/R10-T056/fixture_02_valid_generative_ai_dotnet.md`
- **Input**:
  ```markdown
  * [初学者的生成式 AI .NET - 一门课程](https://github.com/microsoft/Generative-AI-for-beginners-dotnet/tree/main/translations/zh) - Microsoft (GitHub)
  ```
- **Expected Result**:
  - `is_valid`: `True`
  - `title`: `初学者的生成式 AI .NET - 一门课程`
  - `url`: `https://github.com/microsoft/Generative-AI-for-beginners-dotnet/tree/main/translations/zh`
  - `extra`: `Microsoft (GitHub)`
  - `errors`: `[]`
- **Actual Result**:
  - `is_valid`: `True`
  - `title`: `初学者的生成式 AI .NET - 一门课程`
  - `url`: `https://github.com/microsoft/Generative-AI-for-beginners-dotnet/tree/main/translations/zh`
  - `extra`: `Microsoft (GitHub)`
  - `errors`: `[]`
- **Status**: **PASS**

---

### Fixture 3: Valid 动手学深度学习 Entry
- **Fixture ID**: `fixture_03_valid_d2l`
- **File**: `work/R10-T056/fixture_03_valid_d2l.md`
- **Input**:
  ```markdown
  * [动手学深度学习](https://zh.d2l.ai/index.html) - d2lzh
  ```
- **Expected Result**:
  - `is_valid`: `True`
  - `title`: `动手学深度学习`
  - `url`: `https://zh.d2l.ai/index.html`
  - `extra`: `d2lzh`
  - `errors`: `[]`
- **Actual Result**:
  - `is_valid`: `True`
  - `title`: `动手学深度学习`
  - `url`: `https://zh.d2l.ai/index.html`
  - `extra`: `d2lzh`
  - `errors`: `[]`
- **Status**: **PASS**

---

### Fixture 4: Malformed Markdown Link (Space between `]` and `(`)
- **Fixture ID**: `fixture_04_malformed_markdown_link`
- **File**: `work/R10-T056/fixture_04_malformed_markdown_link.md`
- **Input**:
  ```markdown
  * [freeCodeCamp] (https://chinese.freecodecamp.org)
  ```
- **Expected Result**:
  - `is_valid`: `False`
  - `errors` contains: `"space between ']' and '(' is prohibited"`
- **Actual Result**:
  - `is_valid`: `False`
  - `errors`: `["Malformed Markdown link: space between ']' and '(' is prohibited"]`
- **Status**: **PASS**

---

### Fixture 5: Missing URL in Link
- **Fixture ID**: `fixture_05_missing_url`
- **File**: `work/R10-T056/fixture_05_missing_url.md`
- **Input**:
  ```markdown
  * [freeCodeCamp]()
  ```
- **Expected Result**:
  - `is_valid`: `False`
  - `errors` contains: `"empty target URL"`
- **Actual Result**:
  - `is_valid`: `False`
  - `errors`: `["Missing URL: Markdown link has an empty target URL"]`
- **Status**: **PASS**

---

### Fixture 6: Invalid URL Scheme (`ftp://`)
- **Fixture ID**: `fixture_06_invalid_url_scheme`
- **File**: `work/R10-T056/fixture_06_invalid_url_scheme.md`
- **Input**:
  ```markdown
  * [FTP Learning Resource](ftp://example.org/courses/intro.pdf)
  ```
- **Expected Result**:
  - `is_valid`: `False`
  - `errors` contains: `"Unsupported URL scheme 'ftp'"`
- **Actual Result**:
  - `is_valid`: `False`
  - `errors`: `["Unsupported URL scheme 'ftp': only 'http' and 'https' are permitted"]`
- **Status**: **PASS**

---

### Fixture 7: Unicode URL (Chinese Path & Query)
- **Fixture ID**: `fixture_07_unicode_url`
- **File**: `work/R10-T056/fixture_07_unicode_url.md`
- **Input**:
  ```markdown
  * [机器学习导论](https://example.org/课程/机器学习?类别=入门)
  ```
- **Expected Result**:
  - `is_valid`: `True`
  - `title`: `机器学习导论`
  - `url`: `https://example.org/课程/机器学习?类别=入门`
  - `errors`: `[]`
- **Actual Result**:
  - `is_valid`: `True`
  - `title`: `机器学习导论`
  - `url`: `https://example.org/课程/机器学习?类别=入门`
  - `errors`: `[]`
- **Status**: **PASS**

---

### Fixture 8: URL with Query Parameters and Fragment
- **Fixture ID**: `fixture_08_query_and_fragment`
- **File**: `work/R10-T056/fixture_08_query_and_fragment.md`
- **Input**:
  ```markdown
  * [Web 深度开发教程](https://example.org/course?topic=deep-learning&level=advanced#chapter-3) - Example Academy
  ```
- **Expected Result**:
  - `is_valid`: `True`
  - `title`: `Web 深度开发教程`
  - `url`: `https://example.org/course?topic=deep-learning&level=advanced#chapter-3`
  - `extra`: `Example Academy`
  - `errors`: `[]`
- **Actual Result**:
  - `is_valid`: `True`
  - `title`: `Web 深度开发教程`
  - `url`: `https://example.org/course?topic=deep-learning&level=advanced#chapter-3`
  - `extra`: `Example Academy`
  - `errors`: `[]`
- **Status**: **PASS**

---

### Fixture 9: URL Containing Parentheses
- **Fixture ID**: `fixture_09_url_with_parentheses`
- **File**: `work/R10-T056/fixture_09_url_with_parentheses.md`
- **Input**:
  ```markdown
  * [Deep Learning Wikipedia](https://zh.wikipedia.org/wiki/深度学习_(神经网络)) - Wikipedia
  ```
- **Expected Result**:
  - `is_valid`: `True`
  - `title`: `Deep Learning Wikipedia`
  - `url`: `https://zh.wikipedia.org/wiki/深度学习_(神经网络)`
  - `extra`: `Wikipedia`
  - `errors`: `[]`
- **Actual Result**:
  - `is_valid`: `True`
  - `title`: `Deep Learning Wikipedia`
  - `url`: `https://zh.wikipedia.org/wiki/深度学习_(神经网络)`
  - `extra`: `Wikipedia`
  - `errors`: `[]`
- **Status**: **PASS**

---

### Fixture 10: Incorrectly Formatted Resource Row
- **Fixture ID**: `fixture_10_incorrect_resource_row`
- **File**: `work/R10-T056/fixture_10_incorrect_resource_row.md`
- **Input**:
  ```markdown
  - [freeCodeCamp](https://chinese.freecodecamp.org)
  ```
- **Expected Result**:
  - `is_valid`: `False`
  - `errors` contains: `"must start with '* '"`
- **Actual Result**:
  - `is_valid`: `False`
  - `errors`: `["Incorrect row bullet formatting: must start with '* ', found '- '"]`
- **Status**: **PASS**

---

## 2. Actual Scoped Catalogue Validation (`courses/free-courses-zh.md`)

| Source Line | Entry Title | Expected URL | Actual Validation | Status |
|:---:|---|---|---|:---:|
| 13 | `freeCodeCamp` | `https://chinese.freecodecamp.org` | Valid Markdown link, valid HTTPS URL | **PASS** |
| 18 | `初学者的生成式 AI .NET - 一门课程` | `https://github.com/microsoft/Generative-AI-for-beginners-dotnet/tree/main/translations/zh` | Valid Markdown link, valid HTTPS URL, valid author `Microsoft (GitHub)` | **PASS** |
| 19 | `动手学深度学习` | `https://zh.d2l.ai/index.html` | Valid Markdown link, valid HTTPS URL, valid author `d2lzh` | **PASS** |

---

## 3. Self-Test Summary

- Total Test Cases Evaluated: 13
- Passed: 13
- Failed: 0
- Deliberate Failure Simulation Test: verified exit code `1`
- Overall Result: **ALL TESTS PASS**
