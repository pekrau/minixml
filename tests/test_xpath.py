"Test xpath expression evaluation."

import pytest
from minixml import parse, Xpath


@pytest.fixture
def example():
    return parse("""<?xml version="1.0" encoding="UTF-8"?>
<bookstore>
  <book category="cooking">
    <title lang="en">Everyday Italian</title>
    <author>Giada De Laurentiis</author>
    <year>2005</year>
    <price>30.00</price>
  </book>
  <book category="children">
    <title lang="en">Harry Potter</title>
    <author>J K. Rowling</author>
    <year>2005</year>
    <price>29.99</price>
  </book>
  <book category="web">
    <title lang="en">XQuery Kick Start</title>
    <author>James McGovern</author>
    <author>Per Bothner</author>
    <author>Kurt Cagle</author>
    <author>James Linn</author>
    <author>Vaidyanathan Nagarajan</author>
    <year>2003</year>
    <price>49.99</price>
  </book>
  <book category="web">
    <title lang="en">Learning XML</title>
    <author>Erik T. Ray</author>
    <year>2003</year>
    <price>39.95</price>
  </book>
</bookstore>
""")


def test_basic(example):
    "Basic XPaths."
    with pytest.raises(ValueError):
        xpath = Xpath("")

    result = Xpath("/")(example)
    assert len(result) == 1
    assert result[0].tag == "bookstore"

    result = Xpath("/bookstore")(example)
    assert len(result) == 1
    assert result[0].tag == "bookstore"

    result = Xpath("/dummy")(example)
    assert len(result) == 0

    with pytest.raises(ValueError):
        result = Xpath("//")(example)

    result = Xpath("//*")(example)
    assert len(result) == 25
    assert result[0].tag == "bookstore"

    result = Xpath("//book")(example)
    assert len(result) == 4
    assert result[0].tag == "book"

    book = result[0]
    result = Xpath("title")(book)
    assert len(result) == 1

    result = Xpath("//author")(example)
    assert len(result) == 8
    assert result[0].tag == "author"


def test_paths(example):
    result = Xpath("/bookstore/book/title")(example)
    assert len(result) == 4
    assert result[0].text == "Everyday Italian"

    result = Xpath("/bookstore/book/author")(example)
    assert len(result) == 8

    result = Xpath("//book/title")(example)
    assert len(result) == 4

    result = Xpath("//book/author")(example)
    assert len(result) == 8

    result = Xpath("//@lang")(example)
    assert len(result) == 4


def test_indices(example):
    result = Xpath("/bookstore/book[1]/title")(example)
    assert len(result) == 1
    assert result[0].text == "Everyday Italian"


def test_attributes(example):
    result = Xpath("//book[@category]")(example)
    assert len(result) == 4

    result = Xpath("//book[@category='children']")(example)
    assert len(result) == 1
    result = Xpath("title")(result[0])
    assert result[0].text == "Harry Potter"

    result = Xpath("//book[@category!='web']")(example)
    assert len(result) == 2


def test_children(example):
    result = Xpath("//book[title]")(example)
    assert len(result) == 4

    result = Xpath("//book[author='Kurt Cagle']")(example)
    assert len(result) == 1

    result = Xpath("//book[price>35]")(example)
    assert len(result) == 2

    result = Xpath("//book[price>35]/price")(example)
    assert len(result) == 2
    assert result[0].text == "49.99"

    result = Xpath("/bookstore/book[price>35]/title")(example)
    assert len(result) == 2
    assert result[1].text == "Learning XML"


def test_functions(example):
    result = Xpath("//book[last()]")(example)
    assert len(result) == 1
    result = Xpath("title")(result[0])
    assert len(result) == 1
    assert result[0].text == "Learning XML"

    result = Xpath("//book[first()]")(example)
    assert len(result) == 1
    result = Xpath("title")(result[0])
    assert len(result) == 1
    assert result[0].text == "Everyday Italian"

    result = Xpath("//book[position()>2]")(example)
    assert len(result) == 2
    result = Xpath("title")(result[0])
    assert len(result) == 1
    assert result[0].text == "XQuery Kick Start"

    result = Xpath("//book/price[text()]")(example)
    assert len(result) == 4
    assert result[3] == "39.95"
