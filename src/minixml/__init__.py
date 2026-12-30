"Minimalist package for reading, writing, creating and editing an XML element tree."

__version__ = "0.9.5"

from .element import Element
from .io import parse, read, unparse, write
from .xpath import Xpath
