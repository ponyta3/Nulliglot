"""Prompts, copied from each model's own repository / model card (files saved in data/cards/).
Each entry: (system prompt or None, user text, image placed before the text?)."""
_CH_TAGS = ["math", "br", "i", "b", "u", "del", "sup", "sub", "table", "tr", "td", "p", "th", "div", "pre", "h1", "h2", "h3", "h4", "h5", "ul", "ol", "li", "input", "a", "span", "img", "hr", "tbody", "small", "caption", "strong", "thead", "big", "code", "chem"]
_CH_ATTR = ["class", "colspan", "rowspan", "display", "checked", "type", "border", "value", "style", "href", "alt", "align", "data-bbox", "data-label"]
_CH_END = f"""
Only use these tags {_CH_TAGS}, and these attributes {_CH_ATTR}.

Guidelines:
* Inline math: Surround math with <math>...</math> tags. Math expressions should be rendered in KaTeX-compatible LaTeX. Use display for block math.
* Tables: Use colspan and rowspan attributes to match table structure.
* Formatting: Maintain consistent formatting with the image, including spacing, indentation, subscripts/superscripts, and special characters.
* Images: Include a description of any images in the alt attribute of an <img> tag. Do not fill out the src property. Describe in detail inside the div tag. Also convert charts to high fidelity data, and convert diagrams to mermaid.
* Forms: Mark checkboxes and radio buttons properly.
* Text: join lines together properly into paragraphs using <p>...</p> tags.  Use <br> tags for line breaks within paragraphs, but only when absolutely necessary to maintain meaning.
* Chemistry: Use <chem>...</chem> tags for chemical formulas with reactive SMILES.
* Lists: Preserve indents and proper list markers.
* Use the simplest possible HTML structure that accurately represents the content of the block.
* Make sure the text is accurate and easy for a human to read and interpret.  Reading order should be correct and natural.
""".strip()
CHANDRA_LAYOUT = f"""
OCR this image to HTML, arranged as layout blocks.  Each layout block should be a div with the data-bbox attribute representing the bounding box of the block in x0 y0 x1 y1 format.  Bboxes are normalized 0-1000. The data-label attribute is the label for the block.

Use the following labels:
- Caption
- Footnote
- Equation-Block
- List-Group
- Page-Header
- Page-Footer
- Image
- Section-Header
- Table
- Text
- Complex-Block
- Code-Block
- Form
- Table-Of-Contents
- Figure
- Chemical-Block
- Diagram
- Bibliography
- Blank-Page

{_CH_END}
""".strip()
CHANDRA_OCR = f"OCR this image to HTML.\n\n{_CH_END}"
OLMOCR = ("Attached is one page of a document that you must process. "
          "Just return the plain text representation of this document as if you were reading it naturally. Convert equations to LateX and tables to HTML.\n"
          "If there are any figures or charts, label them with the following markdown syntax ![Alt text describing the contents of the figure](page_startx_starty_width_height.png)\n"
          "Return your output as markdown, with a front matter section on top specifying values for the primary_language, is_rotation_valid, rotation_correction, is_table, and is_diagram parameters.")
NANONETS = ("Extract the text from the above document as if you were reading it naturally. Return the tables in html format. Return the equations in LaTeX representation. "
            "If there is an image in the document and image caption is not present, add a small description of the image inside the <img></img> tag; otherwise, add the image caption inside <img></img>. "
            "Watermarks should be wrapped in brackets. Ex: <watermark>OFFICIAL COPY</watermark>. Page numbers should be wrapped in brackets. Ex: <page_number>14</page_number> or <page_number>9/22</page_number>. Prefer using ☐ and ☑ for check boxes.")
GENERIC = ("This is a scanned page of a printed Telugu book. Transcribe all the Telugu text on the page exactly as printed, in reading order, "
           "keeping the original spelling (including the arasunna ఁ and old letter forms). Do not translate, correct, summarise or add anything. Output only the transcription as plain text.")
PROMPTS = {
    "chandra_layout": (None, CHANDRA_LAYOUT, True),
    "chandra_ocr": (None, CHANDRA_OCR, True),
    "olmocr": (None, OLMOCR, False),                       # olmOCR puts the text before the image
    "paddle_ocr": (None, "OCR:", True),
    "dots_ocr": (None, "Extract the text content from this image.", True),
    "deepseek_free": (None, "Free OCR.", True),
    "deepseek_md": (None, "<|grounding|>Convert the document to markdown.", True),
    "nanonets": ("You are a helpful assistant.", NANONETS, True),
    "lighton": (None, "", True),
    "glm": (None, "Text Recognition:", True),
    "hunyuan": (None, "提取文档图片中正文的所有信息用markdown格式表示，其中页眉、页脚部分忽略，表格用html格式表达，文档中公式用latex格式表示，按照阅读顺序组织进行解析。", True),
    "generic": (None, GENERIC, True),
}
