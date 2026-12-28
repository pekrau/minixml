# minixml

Minimalist package for reading, writing, creating and editing an XML element tree.

# Software

There are no external dependencies. Only modules from the standard
Python library are used.

This code has been lovingly hand-crafted. No AI tools were used in its development.

# License

[MIT](https://raw.githubusercontent.com/pekrau/minixml/refs/heads/main/LICENSE)

# Installation

```
pip install minixml
```

# Usage

```python
import minixml

# Create the root element.
svg = minixml.Element("svg", width=320, height=130, xmlns="http://www.w3.org/2000/svg")


# A new element can be created from a parent element.
# It is automatically appended to the parent as a child.
svg.create(
    "rect",
    width=300,
    height=100,
    x=10,
    y=10,
    style="fill:rgb(0,0,255); stroke-width:3; stroke:red",
)


# An element can also be created in isolation and subsequently appended to a parent.
t = minixml.Element("text", x=5, y=15, fill="red")
t.append("I love SVG!")
svg.append(t)


# Accessing and modifying element attributes.
# Note that attribute values are stored as str instances.
assert t["x"] == "5"
t["fill"] = "yellow"
assert t["fill"] == "yellow"


# Serialize the Element tree into XML code; the XML declaration is prepended.
# Ensure that the `unparse` and `parse` functions are inverses of each other.
xmlcode = minixml.unparse(svg)
assert svg == minixml.parse(xmlcode)


# Produce indented XML for viewing.
print(minixml.unparse(svg, indent=2))
```

Produces:

```svg
<?xml version="1.0" encoding="utf-8"?>
<svg width="320" height="130" xmlns="http://www.w3.org/2000/svg">
  <rect width="300" height="100" x="10" y="10" style="fill:rgb(0,0,255); stroke-width:3; stroke:red"/>
  <text x="5" y="15" fill="yellow">I love SVG!</text>
</svg>
```


# Changes

## Version 0.9.5

- Added option `text` to `Element.walk`

## Version 0.9.4

- Allow Python 3.12 and higher.

## Version 0.9.3

- Bump requirements to Python 3.14.

## Version 0.9.2

- Fixed bug in `parse` which stripped blanks wrongly.

## Version 0.9.1

- Fixed bug in `Element.walk()`

## Version 0.9.0

- Renamed method `iter()` to `walk()` (sorry, regretting previous change).

## Version 0.8.0

- Added method `iter()` yielding the element and all its children recursively.
- Removed method `walk()`.
- Corrected type hints.

# API

The `minixml` namespace contains the features most client software will need:

* [Element](#element-objects) (class)
* [parse](#parse) (function)
* [read](#read) (function)
* [unparse](#unparse) (function)
* [write](#write) (function)

These are automatically imported into `minixml` from `minixml.element`
and `minixml.io`, which modules in most cases will not have to be
imported directly by client software.

The following was generated using **pydoc-markdown**
https://github.com/NiklasRosenstein/pydoc-markdown

<a id="minixml"></a>

# minixml

Minimalist package for reading, writing, creating and editing an XML element tree.

<a id="minixml.element"></a>

# minixml.element

Class Element representing an XML element.

An instance of Element has a tag, attributes, children and possibly a
parent. An instance can be part of at most one element tree. All
operations should be performed using the methods described below,
which will maintain the integrity of the references between instances.

<a id="minixml.element.Element"></a>

## Element Objects

```python
class Element()
```

XML element having tag, attributes, parent and children.

<a id="minixml.element.Element.__init__"></a>

#### \_\_init\_\_

```python
def __init__(tag: str, *children, **attributes)
```

The instance is initialized as a root element (i.e. it has no parent).

<a id="minixml.element.Element.__str__"></a>

#### \_\_str\_\_

```python
def __str__()
```

Return the beginning of the element's XML code.

<a id="minixml.element.Element.__getitem__"></a>

#### \_\_getitem\_\_

```python
def __getitem__(key: int | str)
```

- If `key` is int, get the key'th child.
- If `key` is str, get the value of the attribute.

<a id="minixml.element.Element.__setitem__"></a>

#### \_\_setitem\_\_

```python
def __setitem__(key: int | str, value)
```

- If `key` is int, set the key'th child. Convert value to str if not Element.
- If `key` is str, set the value of the attribute. Convert value to str.

<a id="minixml.element.Element.__delitem__"></a>

#### \_\_delitem\_\_

```python
def __delitem__(key: int | str)
```

- If `key` is int, delete the key'th child.
- If `key` is str, delete the attribute.

<a id="minixml.element.Element.__contains__"></a>

#### \_\_contains\_\_

```python
def __contains__(key: str | Element)
```

- If `key` is str, does this element have the given attribute?
- If `key` is an Element instance, is it among the children?

<a id="minixml.element.Element.__iter__"></a>

#### \_\_iter\_\_

```python
def __iter__()
```

Iterate over the children of this element.

<a id="minixml.element.Element.__len__"></a>

#### \_\_len\_\_

```python
def __len__()
```

Return the number of children of this element.

<a id="minixml.element.Element.__eq__"></a>

#### \_\_eq\_\_

```python
def __eq__(other)
```

Are this element and the other equal, recursively? Ignores the parent.

<a id="minixml.element.Element.__iadd__"></a>

#### \_\_iadd\_\_

```python
def __iadd__(other: str | Element)
```

Append the other element to the end of the list of children of this element.

<a id="minixml.element.Element.tag"></a>

#### tag

```python
@property
def tag() -> str
```

Return the tag of this element; read-only.

<a id="minixml.element.Element.parent"></a>

#### parent

```python
@property
def parent() -> None | Element
```

Return the parent, if any, of this element; read-only.

<a id="minixml.element.Element.attributes"></a>

#### attributes

```python
@property
def attributes() -> dict
```

Return the dictionary of the attributes; read only.
This is a shallow copy of the dictionary in the instance. Changing
it will therefore not affect the attributes in the instance.

<a id="minixml.element.Element.children"></a>

#### children

```python
@property
def children() -> list
```

Return the list of children; read only.
This is a shallow copy of the list in the instance. Changing it
will therefore not affect the list of children in the instance.

<a id="minixml.element.Element.text"></a>

#### text

```python
@property
def text() -> str
```

Return the text content of this element.
All children that are non-blank texts are concatenated.

<a id="minixml.element.Element.root"></a>

#### root

```python
@property
def root() -> Element
```

Return the root element of this element. May be self.

<a id="minixml.element.Element.depth"></a>

#### depth

```python
@property
def depth() -> int
```

Depth of hierarchy for this element; number of parent steps to root.

<a id="minixml.element.Element.get"></a>

#### get

```python
def get(key: str, default=None)
```

Get the value of the `key` attribute, or return the default if not present.

<a id="minixml.element.Element.set"></a>

#### set

```python
def set(key: str, value) -> None
```

Set the value (converted to str) of the attribute in this element.

<a id="minixml.element.Element.index"></a>

#### index

```python
def index(other: str | Element) -> int
```

Return the position for `other` among the children of this element.
Checks for element equality, not identity.

Raise ValueError if not present.

<a id="minixml.element.Element.append"></a>

#### append

```python
def append(other: str | Element) -> None
```

Append `other` element to the end of the list of children of this element.

<a id="minixml.element.Element.insert"></a>

#### insert

```python
def insert(i: int, other: str | Element) -> None
```

Insert `other` at position `i` in the list of children of this element.

<a id="minixml.element.Element.replace"></a>

#### replace

```python
def replace(i: int, other: str | Element) -> str | Element
```

Replace the element at position `i` in the list of children of
this element with `other`. The replaced element is returned.

<a id="minixml.element.Element.pop"></a>

#### pop

```python
def pop(i: int | None = None) -> str | Element
```

Remove the element at position i (last if None) and return it.

<a id="minixml.element.Element.free"></a>

#### free

```python
def free() -> Element
```

Remove this element from its parent, if any. Return itself.

<a id="minixml.element.Element.create"></a>

#### create

```python
def create(tag: str, **attributes) -> Element
```

Create an element with the given tag and attributes,
and append to the children of this element.

Return the created element.

<a id="minixml.element.Element.copy"></a>

#### copy

```python
def copy() -> Element
```

Make a copy of this element and its children (i.e. deepcopy).
The returned copy element has no parent.

<a id="minixml.element.Element.walk"></a>

#### walk

```python
def walk(text=True)
```

Yield this element and all its Element children down the tree recursively.

- If `text` is True, then elements that are str instances are also yielded,
  else skip those.

<a id="minixml.element.Element.diff"></a>

#### diff

```python
def diff(other: Element)
```

Return the first difference between this element and the other, recursively.
Ignores the parents of this element and the other.
Return a tuple describing the difference, or None.

<a id="minixml.io"></a>

# minixml.io

Parse XML code into an Element tree, and unparse an Element tree into XML code.

<a id="minixml.io.parse"></a>

#### parse

```python
def parse(content: str, element_class=Element)
```

Parse the given XML content (string). Return the root XML element.

<a id="minixml.io.read"></a>

#### read

```python
def read(filepath_or_stream, element_class=Element)
```

Read and parse the file given by its path, or the open file object.
Return the root Element.

<a id="minixml.io.unparse"></a>

#### unparse

```python
def unparse(element: Element,
            indent: int = 0,
            decl: str = '<?xml version="1.0" encoding="utf-8"?>')
```

Return the XML code for the element and its children as a string.

- `indent` is the number of blanks to use for each indentation level.
- `decl` is output first if it is non-empty.

<a id="minixml.io.write"></a>

#### write

```python
def write(outfile,
          element: Element,
          indent: int = 0,
          decl: str = '<?xml version="1.0" encoding="utf-8"?>')
```

Write the XML of the element and its children into the open file object.

- `indent` is the number of blanks to use for each indentation level.
- `decl` is output first if it is non-empty.

<a id="minixml.io.ContentHandler"></a>

## ContentHandler Objects

```python
class ContentHandler(xml.sax.ContentHandler)
```

Handle XML SAX parse events, turning them into an Element tree.

