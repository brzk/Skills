---
name: israeli-book-price-checker
description: Check and compare book prices across Israeli Hebrew book websites. Use this skill whenever the user wants to buy a book and mentions checking prices, finding the cheapest option, or comparing book stores in Israel. Trigger this skill for any request like "how much does [book] cost", "where can I buy [book] in Israel", "compare prices for [book]", or "find me the cheapest [book]" — even if the user doesn't explicitly say "Israel" or "Hebrew sites".
---

# Israeli Book Price Checker

This skill helps the user find and compare book prices across major Israeli book retailers, then presents results as a price comparison table sorted cheapest first with direct purchase links.

## Target Sites

Always search ALL of these sites for every request:

| Site | URL | Physical | Digital | Notes |
|------|-----|----------|---------|-------|
| צומת ספרים | tzomet-sfarim.co.il | ✅ | ✅ | Large Israeli chain |
| סטימצקי | steimatzky.co.il | ✅ | ✅ | Largest Israeli book chain |
| ספרים ועוד | e-vrit.co.il | ✅ | ✅ | Online Israeli bookstore |
| ספרי נייר | sfarim.co.il | ✅ | ❌ | Physical only |
| סיפור חוזר | rebooks.org.il | ✅ | ❌ | Second-hand physical only |

## Workflow

### Step 1: Identify the Book

- Accept input in Hebrew or English
- If the user gives an English title, also search for the Hebrew translated title (many Israeli sites list books under their Hebrew name)
- If ambiguous (e.g., common name), ask the user to clarify author or ISBN

### Step 2: Search Each Site

Use web search to find the book on each site. Search for **both physical and digital** versions simultaneously. Use targeted queries like:

**Physical:**
- `"[book title]" site:steimatzky.co.il`
- `"[book title]" site:tzomet-sfarim.co.il`
- `"[book title]" site:sfarim.co.il`
- `"[book title]" site:e-vrit.co.il`
- `"[book title]" site:rebooks.org.il`

**Digital (ebook):**
- `"[book title]" ספר דיגיטלי site:steimatzky.co.il`
- `"[book title]" ספר דיגיטלי site:tzomet-sfarim.co.il`
- `"[book title]" ספר דיגיטלי site:e-vrit.co.il`

Also try the Hebrew title if the input was in English:
- `"[hebrew title]" site:steimatzky.co.il`

If a `site:` search doesn't return results, try a general query like `[book title] steimatzky מחיר`.

### Step 3: Fetch Price Details

For each site that appears in search results, use `web_fetch` to retrieve the product page and extract:
- **Price** (in ₪) — for both physical and digital versions if available
- **Format** — physical (📖) or digital/ebook (📱)
- **Availability** (in stock / out of stock)
- **Direct product page URL** — separate URLs for physical and digital if they differ
- **Discount or sale price** if applicable (some sites show both original and sale price)

**⚠️ Site-specific: ספרים ועוד (e-vrit.co.il)**
This site shows physical and digital books on the **same product page** with separate tabs/sections:
- `ספר מודפס` = physical book price (often higher, e.g. ₪100)
- `ספר דיגיטלי` = digital book price (often lower, e.g. ₪49)

**Do NOT rely on the JSON-LD / schema.org `"price"` field** — it typically reflects only one format (usually the digital price). Instead, explicitly search the page text for both `ספר מודפס` and `ספר דיגיטלי` sections and extract each price separately. If `web_fetch` returns only one price, flag it and note which format it likely represents.

Note for סיפור חוזר (rebooks.org.il): this is a second-hand site, so prices will naturally be lower and condition may vary. Note this in the table. Digital versions are not available here.

### Step 4: Present Results

Display **two separate tables** — one for physical books, one for digital — each sorted cheapest first. If no digital version exists for the book, skip the digital table and note it.

```
## 📚 [Book Title] — השוואת מחירים

### 📖 ספר פיזי
| חנות | מחיר | זמינות | קישור |
|------|------|--------|-------|
| סיפור חוזר ♻️ | ₪39 | ✅ במלאי | [לרכישה](url) |
| ספרי נייר | ₪67 | ✅ במלאי | [לרכישה](url) |
| צומת ספרים | ₪72 | ✅ במלאי | [לרכישה](url) |
| ספרים ועוד | ₪79 | ✅ במלאי | [לרכישה](url) |
| סטימצקי | ₪89 | ❌ אזל | [לפרטים](url) |

💡 **הכי זול (פיזי):** סיפור חוזר — ₪39 (משומש) | ספרי נייר — ₪67 (חדש)

### 📱 ספר דיגיטלי
| חנות | מחיר | קישור |
|------|------|-------|
| צומת ספרים | ₪39 | [לרכישה](url) |
| ספרים ועוד | ₪45 | [לרכישה](url) |
| סטימצקי | ₪49 | [לרכישה](url) |

💡 **הכי זול (דיגיטלי):** צומת ספרים — ₪39

♻️ סיפור חוזר מוכר ספרים משומשים בלבד — המחיר עשוי לשקף מצב הספר.
📱 ספרים דיגיטליים זמינים רק בצומת ספרים, סטימצקי וספרים ועוד.
```

If no digital version is found across any site, add a note:
> `📱 גרסה דיגיטלית לא נמצאה באף אחד מהאתרים.`

### Step 5: Handle Missing Results

- If a site has no result for the book, mark it as `—` (not found) in the table
- If NO sites return results, suggest the user try searching by ISBN or check if the book has a Hebrew translation with a different title
- Always show the full table even with missing entries, so the user knows which sites were checked

## Notes

- Prices on Israeli sites are in **₪ (NIS)**
- Some sites (especially סטימצקי) show member prices vs. regular prices — note both if found
- סיפור חוזר is second-hand physical only — always flag this clearly so the user isn't surprised
- If the book is in English and sold in Israel, it may appear on some sites but not others
- Digital versions are only available on: צומת ספרים, סטימצקי, ספרים ועוד
- Digital prices are usually lower than physical — always highlight the cheapest option per format
- Some books (especially older or niche titles) may not have a digital version at all — that's normal, just note it
