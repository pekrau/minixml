"XPath evaluator."

import string

# First character of identifier.
IDFIRST = frozenset(string.ascii_letters)

# Subsequence characters of identifier.
IDCHARS = frozenset(string.ascii_letters + string.digits + "-_.")

# Single-character delimiters.
DELIMITERS = frozenset("*@|=+-[]()")
STRING_DELIMITERS = ('"', "'")

# Comparison tokens.
COMPARISONS = frozenset(["=", "!=", "<", "<=", ">", ">="])


class Xpath:
    "XPath evaluator."

    def __init__(self, path):
        "Initialize with the path to select by."
        self.path = path
        if not path:
            raise ValueError("empty path given")
        # Parse the path into tokens.
        self._tokens = []
        path_chars = self.path_chars_generator()
        for char in path_chars:
            match char:
                case "/":
                    try:
                        char = next(path_chars)
                        if char == "/":
                            self._tokens.append("//")
                        else:
                            self._tokens.append("/")
                            self.backtrack()
                    except StopIteration:
                        self._tokens.append("/")
                        return
                case ".":
                    char = next(path_chars)
                    if char == ".":
                        self._tokens.append("..")
                    else:
                        self._tokens.append(".")
                        self.backtrack()
                case '"':
                    chars = [char]
                    for char in path_chars:
                        chars.append(char)
                        if char == '"':
                            self._tokens.append("".join(chars))
                            break
                    else:
                        raise ValueError
                case "'":
                    chars = [char]
                    for char in path_chars:
                        chars.append(char)
                        if char == "'":
                            self._tokens.append("".join(chars))
                            break
                    else:
                        raise ValueError
                case "!":
                    char = next(path_chars)
                    if char == "=":
                        self._tokens.append("!=")
                    else:
                        raise ValueError
                case "<":
                    char = next(path_chars)
                    if char == "=":
                        self._tokens.append("<=")
                    else:
                        self._tokens.append("<")
                        self.backtrack()
                case ">":
                    char = next(path_chars)
                    if char == "=":
                        self._tokens.append(">=")
                    else:
                        self._tokens.append(">")
                        self.backtrack()
                case _:
                    if char in DELIMITERS:
                        self._tokens.append(char)
                    elif char in IDCHARS:
                        chars = [char]
                        for char in path_chars:
                            if char in IDCHARS:
                                chars.append(char)
                            else:
                                self.backtrack()
                                break
                        self._tokens.append("".join(chars))
                    else:
                        raise ValueError

    def __call__(self, elem):
        "Evaluate given the Element instance. Return the list of selected items."
        self.tokens = self.tokens_generator()
        try:
            self.first_selection(elem)
            for token in self.tokens:
                match token:
                    case "/":
                        pass
                    case "[":
                        self.predicate_selection()
                    case _:
                        if is_identifier(token):
                            result2 = []
                            for el1 in self.selected:
                                for el2 in el1.element_children:
                                    if token == el2.tag:
                                        result2.append(el2)
                            self.selected = result2
                        else:
                            raise ValueError
        except ValueError:
            raise ValueError(f"invalid path '{self.path}'")
        return self.selected

    def first_selection(self, elem):
        match token := next(self.tokens):
            case "/":
                try:
                    token = next(self.tokens)
                except StopIteration:
                    self.selected = [elem.root]
                else:
                    if token == elem.root.tag:
                        self.selected = [elem.root]
                    else:
                        self.selected = []
            case "*":
                self.selected = [elem]
            case "//":
                try:
                    token = next(self.tokens)
                except StopIteration:
                    raise ValueError
                if token == "*":
                    self.selected = list(elem.walk(text=False))
                elif token == "@":
                    token = next(self.tokens)
                    if not is_identifier(token):
                        raise ValueError
                    self.selected = []
                    for e in elem.walk(text=False):
                        try:
                            self.selected.append(f'{token}="{e[token]}"')
                        except KeyError:
                            pass
                elif is_identifier(token):
                    self.selected = [e for e in elem.walk(text=False) if e.tag == token]
                else:
                    raise ValueError
            case _:
                if is_identifier(token):
                    self.selected = [c for c in elem.element_children if token == c.tag]
                else:
                    raise ValueError

    def predicate_selection(self):
        try:
            token = next(self.tokens)
        except StopIteration:
            raise ValueError
        if token == "@":
            self.attribute_predicate_selection()
        elif is_identifier(token):
            if next(self.tokens) == "(":
                self.function_predicate_selection(token)
            else:
                self.backtrack()
                self.children_predicate_selection(token)
        else:
            self.index_selection(token)

    def attribute_predicate_selection(self):
        attr = next(self.tokens)
        op = next(self.tokens)
        if op in COMPARISONS:  # Test attribute value.
            value = next(self.tokens)
            if is_string(value):
                value = value[1:-1]  # Remove quotes.
            else:
                try:
                    value = int(value)
                except (ValueError, TypeError):
                    try:
                        value = float(value)
                    except (ValueError, TypeError):
                        raise NotImplemented
            match op:
                case "=":
                    func = lambda e: e.get(attr) == value
                case "!=":
                    func = lambda e: e.get(attr) != value
                case "<":
                    func = lambda e: e.get(attr) < value
                case "<=":
                    func = lambda e: e.get(attr) <= value
                case ">":
                    func = lambda e: e.get(attr) > value
                case ">=":
                    func = lambda e: e.get(attr) >= value
                case _:
                    raise ValueError
            self.selected = [e for e in self.selected if func(e)]
            if next(self.tokens) != "]":  # End of predicate.
                raise ValueError
        elif op == "]":  # Test for attribute presence.
            self.selected = [e for e in self.selected if attr in e]
        else:
            raise ValueError

    def function_predicate_selection(self, token):
        match token:

            case "first":
                if next(self.tokens) != ")":
                    raise ValueError
                if (
                    next(self.tokens) != "]"
                ):  # Not implemented: expression after 'first()'
                    raise ValueError
                self.selected = [self.selected[0]]

            case "position":
                if next(self.tokens) != ")":
                    raise ValueError
                op = next(self.tokens)
                if op not in COMPARISONS:
                    raise ValueError
                value = int(next(self.tokens))
                try:
                    match op:
                        case "=":
                            self.selected = [self.selected[value - 1]]
                        case "!=":
                            self.selected.pop(value - 1)
                        case "<":
                            self.selected = self.selected[: value - 1]
                        case "<=":
                            self.selected = self.selected[:value]
                        case ">":
                            self.selected = self.selected[value:]
                        case ">=":
                            self.selected = self.selected[value - 1 :]
                        case _:
                            raise ValueError
                except IndexError:
                    raise ValueError
                if next(self.tokens) != "]":  # End of predicate.
                    raise ValueError

            case "last":
                if next(self.tokens) != ")":
                    raise ValueError
                if (
                    next(self.tokens) != "]"
                ):  # Not implemented: expression after 'last()'
                    raise ValueError
                self.selected = [self.selected[-1]]

            case "text":
                if next(self.tokens) != ")":
                    raise ValueError
                self.selected = [e.text for e in self.selected]
                if next(self.tokens) != "]":  # End of predicate.
                    raise ValueError

            case _:
                raise ValueError

    def children_predicate_selection(self, token):
        op = next(self.tokens)
        if op in COMPARISONS:  # Test child element values.
            value = next(self.tokens)
            if is_string(value):
                value = value[1:-1]  # Remove quotes.
                convert = str
            else:
                value = number(value)
                convert = number
            match op:
                case "=":
                    func = lambda e: convert(e.text) == value
                case "!=":
                    func = lambda e: convert(e.text) != value
                case "<":
                    func = lambda e: convert(e.text) < value
                case "<=":
                    func = lambda e: convert(e.text) <= value
                case ">":
                    func = lambda e: convert(e.text) > value
                case ">=":
                    func = lambda e: convert(e.text) >= value
                case _:
                    raise ValueError
            result2 = []
            for e in self.selected:
                for c in e.element_children:
                    if token == c.tag and func(c):
                        result2.append(e)
                        break
            self.selected = result2
            if next(self.tokens) != "]":  # End of predicate.
                raise ValueError
        elif op == "]":  # for Test child presence.
            result2 = []
            for e in self.selected:
                for c in e.element_children:
                    if token == c.tag:
                        result2.append(e)
                        break
            self.selected = result2
        else:
            raise ValueError

    def index_selection(self, token):
        if next(self.tokens) != "]":  # End of predicate.
            raise ValueError
        try:
            self.selected = [self.selected[int(token) - 1]]
        except (IndexError, ValueError):
            raise ValueError

    def path_chars_generator(self):
        "Return a generator of path characters."
        self.pos = 0
        while self.pos < len(self.path):
            char = self.path[self.pos]
            self.pos += 1
            yield char

    def tokens_generator(self):
        "Return a generator of tokens."
        self.pos = 0
        while self.pos < len(self._tokens):
            token = self._tokens[self.pos]
            self.pos += 1
            yield token

    def backtrack(self):
        "Let the current generator move one step back."
        self.pos -= 1
        assert self.pos >= 0


def is_identifier(token):
    if not token:
        return False
    if token[0] not in IDFIRST:
        return False
    return all([c in IDCHARS for c in token[1:]])


def is_string(token):
    if len(token) <= 1:
        return False
    return token[0] in STRING_DELIMITERS and token[-1] in STRING_DELIMITERS


def number(s):
    try:
        return int(s)
    except ValueError:
        return float(s)
