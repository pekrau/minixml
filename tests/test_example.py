"Test the example code in README.md"

import pytest

import minixml


def test_example():
    # Create the root element.
    svg = minixml.Element(
        "svg", width=320, height=130, xmlns="http://www.w3.org/2000/svg"
    )

    # A new element can be created from a parent element.
    # It is automatically appended to the parent as a child.
    svg.create(
        "rect",
        width=300,
        height=100,
        x=10,
        y=10,
        style="fill:rgb(0,0,255);stroke-width:3;stroke:red",
    )

    # An element can also be created from scratch and subsequently appended.
    t = minixml.Element("text", x=5, y=15, fill="red")
    t.append("I love SVG!")
    svg.append(t)

    # Accessing and modifying element attributes.
    assert t["x"] == "5"
    t["fill"] = "yellow"
    assert t["fill"] == "yellow"

    # Serialize the Element tree into XML code; the XML declaration is prepended.
    # Ensure that the `unparse` and `parse` functions are inverses of each other.
    xmlcode = minixml.unparse(svg)
    assert svg == minixml.parse(xmlcode)

    # Produce indented XML for viewing.
    print(minixml.unparse(svg, indent=2))


if __name__ == "__main__":
    test_example()
