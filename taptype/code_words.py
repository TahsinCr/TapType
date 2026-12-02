"""Curated lowercase multi-language programming vocabulary for programmer mode."""

from __future__ import annotations

from collections.abc import Iterable

CODE_LANGUAGES: tuple[str, ...] = (
    "python",
    "javascript",
    "typescript",
    "cpp",
    "c",
    "csharp",
    "java",
    "swift",
    "kotlin",
    "react_native",
    "html",
    "css",
    "go",
    "rust",
    "sql",
)

# Core everyday tokens per language (combined into CODE_WORDS for `code · all`).
_RAW_CODE_WORDS: dict[str, tuple[str, ...]] = {
    "python": (
        "def", "class", "import", "from", "return", "yield", "async", "await", "lambda", "with",
        "try", "except", "finally", "raise", "assert", "pass", "break", "continue", "for",
        "while", "if", "elif", "else", "match", "case", "in", "is", "not", "and", "or", "none",
        "true", "false", "self", "super", "print", "input", "open", "len", "range", "enumerate",
        "zip", "map", "filter", "sorted", "reversed", "list", "dict", "set", "tuple", "str",
        "int", "float", "bool", "bytes", "any", "all", "sum", "min", "max", "isinstance", "type",
        "property", "staticmethod", "classmethod", "dataclass", "pip", "pytest", "asyncio",
        "path", "json", "sys", "os", "typing", "optional", "sequence",
    ),
    "javascript": (
        "const", "let", "var", "function", "return", "async", "await", "import", "export",
        "default", "class", "extends", "super", "this", "new", "typeof", "instanceof", "delete",
        "try", "catch", "finally", "throw", "if", "else", "switch", "case", "break", "continue",
        "for", "while", "null", "undefined", "true", "false", "console", "log", "document",
        "window", "fetch", "promise", "resolve", "reject", "then", "json", "stringify", "parse",
        "array", "object", "map", "set", "filter", "reduce", "foreach", "find", "includes",
        "push", "pop", "slice", "splice", "split", "join", "trim", "timeout", "interval",
        "localstorage", "queryselector", "addeventlistener",
    ),
    "typescript": (
        "interface", "type", "enum", "namespace", "implements", "abstract", "readonly",
        "private", "protected", "public", "override", "keyof", "typeof", "infer", "extends",
        "unknown", "never", "any", "void", "string", "number", "boolean", "bigint", "symbol",
        "object", "null", "undefined", "record", "partial", "required", "pick", "omit",
        "exclude", "extract", "nonnullable", "returntype", "parameters", "awaited", "promise",
        "readonlyarray", "as", "satisfies", "declare", "module", "export", "import", "generic",
        "union", "tuple", "tsconfig",
    ),
    "cpp": (
        "include", "namespace", "using", "template", "typename", "auto", "constexpr", "nullptr",
        "virtual", "override", "final", "friend", "mutable", "inline", "static", "extern",
        "const", "struct", "class", "enum", "public", "private", "protected", "operator",
        "sizeof", "throw", "try", "catch", "new", "delete", "return", "std", "cout", "cin",
        "cerr", "endl", "vector", "string", "map", "set", "pair", "tuple", "array", "deque",
        "list", "optional", "variant", "span", "unique", "shared", "weak", "move", "forward",
        "sort", "find", "push", "emplace", "size", "begin", "end", "thread", "mutex", "atomic",
        "future",
    ),
    "c": (
        "include", "define", "ifdef", "ifndef", "endif", "int", "char", "short", "long", "float",
        "double", "void", "unsigned", "signed", "const", "static", "extern", "volatile",
        "struct", "union", "enum", "typedef", "sizeof", "return", "break", "continue", "switch",
        "case", "default", "for", "while", "do", "if", "else", "null", "true", "false", "bool",
        "printf", "scanf", "fprintf", "sprintf", "snprintf", "malloc", "calloc", "realloc",
        "free", "memcpy", "memset", "strlen", "strcmp", "strcpy", "fopen", "fclose", "fread",
        "fwrite", "exit", "assert", "stdio", "stdlib",
    ),
    "csharp": (
        "namespace", "using", "class", "struct", "record", "interface", "enum", "delegate",
        "event", "public", "private", "protected", "internal", "static", "readonly", "const",
        "sealed", "abstract", "virtual", "override", "partial", "async", "await", "yield",
        "return", "var", "dynamic", "object", "string", "bool", "int", "long", "float",
        "double", "decimal", "char", "void", "null", "true", "false", "new", "this", "base",
        "typeof", "nameof", "switch", "when", "where", "ref", "out", "console", "writeline",
        "readline", "list", "dictionary", "hashset", "task", "linq", "select", "groupby",
        "orderby", "tolist", "stringbuilder", "dotnet",
    ),
    "java": (
        "package", "import", "class", "interface", "enum", "record", "extends", "implements",
        "public", "private", "protected", "static", "final", "abstract", "synchronized",
        "volatile", "void", "boolean", "byte", "short", "int", "long", "float", "double",
        "char", "var", "null", "true", "false", "this", "super", "new", "instanceof", "return",
        "throw", "throws", "try", "catch", "finally", "if", "else", "switch", "case", "for",
        "while", "override", "string", "object", "system", "println", "arraylist", "hashmap",
        "hashset", "list", "map", "set", "optional", "stream", "collect", "thread", "runnable",
        "exception", "stringbuilder", "arrays", "collections",
    ),
    "swift": (
        "import", "struct", "class", "enum", "protocol", "extension", "actor", "func", "init",
        "deinit", "var", "let", "typealias", "guard", "defer", "if", "else", "switch", "case",
        "default", "where", "for", "in", "while", "repeat", "break", "continue", "return",
        "throw", "throws", "try", "catch", "async", "await", "some", "any", "inout", "mutating",
        "static", "final", "open", "public", "internal", "private", "weak", "unowned", "lazy",
        "override", "nil", "self", "super", "true", "false", "optional", "result", "array",
        "dictionary", "set", "string", "int", "double", "bool", "codable", "hashable",
        "equatable", "identifiable", "state", "binding", "observable", "swiftui", "view",
        "task", "mainactor",
    ),
    "kotlin": (
        "package", "import", "fun", "val", "var", "class", "data", "sealed", "enum", "object",
        "companion", "interface", "abstract", "open", "final", "override", "inline", "suspend",
        "coroutine", "lateinit", "by", "lazy", "private", "protected", "internal", "public",
        "const", "if", "else", "when", "for", "while", "do", "break", "continue", "return",
        "throw", "try", "catch", "finally", "is", "as", "in", "this", "super", "null", "true",
        "false", "unit", "nothing", "any", "int", "long", "double", "float", "boolean",
        "string", "list", "mutablelist", "map", "mutablemap", "set", "flow", "stateflow",
        "launch", "async", "withcontext", "runblocking", "let", "apply", "also", "run", "with",
        "println", "composable", "remember",
    ),
    "react_native": (
        "usestate", "useeffect", "usecontext", "usereducer", "usecallback", "usememo", "useref",
        "flatlist", "sectionlist", "scrollview", "safeareaview", "view", "text", "textinput",
        "image", "button", "pressable", "touchableopacity", "activityindicator", "modal",
        "refreshcontrol", "statusbar", "switch", "stylesheet", "dimensions", "platform",
        "animated", "easing", "appearance", "usecolorscheme", "backhandler", "appstate",
        "linking", "alert", "share", "keyboard", "asyncstorage", "expo", "metro", "hermes",
        "navigation", "usenavigation", "useroute", "props", "state", "render", "component",
        "flexbox", "padding", "margin", "renderitem", "keyextractor",
    ),
    "html": (
        "html", "head", "body", "title", "meta", "link", "script", "style", "header", "footer",
        "nav", "main", "section", "article", "aside", "div", "span", "form", "input", "label",
        "button", "select", "option", "textarea", "fieldset", "table", "thead", "tbody", "tr",
        "th", "td", "ul", "ol", "li", "img", "picture", "video", "audio", "source", "canvas",
        "svg", "iframe", "anchor", "strong", "code", "pre", "blockquote", "br", "hr", "href",
        "src", "alt", "class", "id", "placeholder", "required", "disabled", "checked", "value",
        "type", "doctype", "aria",
    ),
    "css": (
        "display", "flex", "grid", "block", "inline", "none", "position", "relative",
        "absolute", "fixed", "sticky", "top", "right", "bottom", "left", "width", "height",
        "margin", "padding", "border", "radius", "color", "background", "font", "family",
        "weight", "size", "opacity", "visibility", "overflow", "hidden", "scroll", "shadow",
        "transform", "transition", "animation", "keyframes", "hover", "focus", "active",
        "before", "after", "media", "root", "var", "calc", "rem", "em", "px", "vh", "vw",
        "center", "stretch", "wrap", "nowrap", "column", "row", "gap", "cursor", "pointer",
        "solid", "dashed", "linear", "gradient", "scale", "rotate", "translate", "inherit",
        "initial", "unset", "important", "clear", "float", "content",
    ),
    "go": (
        "package", "import", "func", "var", "const", "type", "struct", "interface", "map",
        "chan", "go", "select", "defer", "return", "if", "else", "switch", "case", "default",
        "for", "range", "break", "continue", "nil", "true", "false", "iota", "bool", "string",
        "byte", "rune", "int", "float", "error", "any", "make", "new", "len", "cap", "append",
        "copy", "delete", "close", "panic", "recover", "println", "sprintf", "fmt", "http",
        "json", "context", "mutex", "waitgroup", "goroutine", "slice", "marshal", "unmarshal",
    ),
    "rust": (
        "fn", "let", "mut", "const", "static", "pub", "crate", "mod", "use", "super", "self",
        "struct", "enum", "trait", "impl", "for", "type", "where", "as", "in", "ref", "move",
        "async", "await", "dyn", "unsafe", "match", "if", "else", "loop", "while", "break",
        "continue", "return", "true", "false", "option", "some", "none", "result", "ok", "err",
        "box", "rc", "arc", "mutex", "vec", "string", "str", "hashmap", "hashset", "send",
        "sync", "copy", "clone", "debug", "default", "drop", "from", "into", "iterator",
        "unwrap", "expect", "iter", "collect", "println", "format", "cargo", "derive", "borrow",
        "lifetime",
    ),
    "sql": (
        "select", "distinct", "from", "where", "and", "or", "not", "in", "between", "like",
        "ilike", "is", "null", "as", "join", "inner", "left", "right", "full", "outer",
        "cross", "on", "group", "by", "having", "order", "asc", "desc", "limit", "offset",
        "union", "insert", "into", "values", "update", "set", "delete", "create", "alter",
        "drop", "table", "view", "index", "primary", "key", "foreign", "references", "unique",
        "default", "begin", "commit", "rollback", "with", "case", "when", "then", "else",
        "end", "count", "sum", "avg", "min", "max", "coalesce", "cast", "exists", "varchar",
        "integer", "boolean", "timestamp",
    ),
}

# Deeper intermediate/advanced language-specific tokens powering individual language sub-modes.
_RAW_EXTENDED_CODE_WORDS: dict[str, tuple[str, ...]] = {
    "python": (
        "nonlocal", "del", "global", "callable", "getattr", "setattr", "hasattr", "delattr",
        "issubclass", "repr", "format", "iter", "next", "slice", "bytearray", "frozenset",
        "memoryview", "complex", "divmod", "pow", "round", "abs", "chr", "ord", "hex", "bin",
        "oct", "vars", "dir", "locals", "globals", "protocol", "typeddict", "literal",
        "annotated", "functools", "itertools", "collections", "defaultdict", "counter", "deque",
        "namedtuple", "pathlib", "subprocess", "threading", "multiprocessing", "logging",
        "argparse", "unittest", "contextlib", "lrucache", "wraps", "traceback", "exception",
        "valueerror", "typeerror", "keyerror", "runtimeerror", "generator", "coroutine",
        "comprehension", "metaclass", "slots",
    ),
    "javascript": (
        "symbol", "bigint", "proxy", "reflect", "weakmap", "weakset", "regexp", "date", "error",
        "typeerror", "syntaxerror", "math", "floor", "ceil", "number", "string", "boolean",
        "arraybuffer", "dataview", "typedarray", "blob", "file", "filereader", "formdata",
        "urlsearchparams", "abortcontroller", "headers", "response", "request", "sessionstorage",
        "indexeddb", "websocket", "worker", "broadcastchannel", "mutationobserver",
        "intersectionobserver", "requestanimationframe", "cleartimeout", "clearinterval",
        "preventdefault", "stoppropagation", "removeeventlistener", "flatmap", "some", "every",
        "findindex", "indexof", "startswith", "endswith", "replaceall", "encodeuricomponent",
        "decodeuricomponent", "prototype", "closure", "hoisting", "destructuring", "spread",
        "generator", "yield", "debugger", "void",
    ),
    "typescript": (
        "instancetype", "constructorparameters", "thistype", "uppercase", "lowercase",
        "capitalize", "uncapitalize", "readonlymap", "readonlyset", "iterableiterator",
        "asynciterable", "generator", "asyncgenerator", "propertykey", "asserts", "is",
        "intersection", "discriminated", "narrowing", "typeguard", "overloads", "covariant",
        "contravariant", "variadic", "mapped", "conditional", "indexed", "branded", "nominal",
        "ambient", "decorator", "strictnullchecks", "noimplicitany", "isolatedmodules",
        "esmoduleinterop", "declaration", "sourcemap", "bundler", "const", "let", "function",
        "class", "super", "this", "async", "await", "return", "switch", "case",
    ),
    "cpp": (
        "consteval", "constinit", "decltype", "noexcept", "explicit", "volatile", "concept",
        "requires", "typeid", "alignof", "alignas", "coawait", "coyield", "coreturn",
        "stringview", "unorderedmap", "unorderedset", "multimap", "multiset", "priorityqueue",
        "stack", "bitset", "makeunique", "makeshared", "transform", "accumulate", "lowerbound",
        "upperbound", "binarysearch", "reverse", "erase", "reserve", "capacity", "filesystem",
        "chrono", "duration", "conditionvariable", "lockguard", "uniquelock", "sharedlock",
        "promise", "packagedtask", "function", "bind", "ranges", "views", "format", "println",
        "runtimeerror", "logicerror", "raii", "vtable", "iterator", "allocator",
    ),
    "c": (
        "undef", "elif", "pragma", "register", "restrict", "inline", "alignof", "goto", "eof",
        "errno", "strerror", "perror", "memmove", "memcmp", "strncmp", "strncpy", "strcat",
        "strncat", "strchr", "strrchr", "strstr", "strtok", "strtol", "strtoul", "strtod",
        "fgets", "fputs", "fgetc", "fputc", "getchar", "putchar", "fseek", "ftell", "rewind",
        "fflush", "feof", "ferror", "remove", "rename", "tmpfile", "qsort", "bsearch", "abort",
        "atexit", "getenv", "system", "signal", "raise", "setjmp", "longjmp", "stdint",
        "stdbool", "stddef", "limits", "ctype", "unistd", "pthread", "mmap", "munmap", "ioctl",
        "fcntl", "socket", "fork", "waitpid", "pipe",
    ),
    "csharp": (
        "stackalloc", "checked", "unchecked", "lock", "fixed", "unsafe", "extern", "params",
        "init", "required", "file", "nint", "nuint", "sbyte", "ushort", "uint", "ulong",
        "ienumerable", "iqueryable", "icollection", "ilist", "idictionary", "idisposable",
        "iasyncdisposable", "valuetask", "cancellationtoken", "concurrentdictionary", "span",
        "memory", "readonlyspan", "selectmany", "firstordefault", "singleordefault", "toarray",
        "todictionary", "aggregate", "distinct", "httpclient", "jsonserializer", "regex",
        "guid", "datetime", "timespan", "datetimeoffset", "nullable", "exception",
        "argumentnullexception", "invalidoperationexception", "entityframework", "aspnet",
        "middleware", "dependencyinjection", "ilogger", "configuration", "pattern", "extension",
    ),
    "java": (
        "transient", "native", "strictfp", "sealed", "permits", "assert", "functionalinterface",
        "deprecated", "suppresswarnings", "stringbuffer", "linkedlist", "linkedhashmap",
        "treemap", "treeset", "concurrenthashmap", "priorityqueue", "arraydeque", "queue",
        "deque", "iterable", "iterator", "comparable", "comparator", "predicate", "consumer",
        "supplier", "bifunction", "completablefuture", "executorservice", "executors", "future",
        "callable", "autocloseable", "throwable", "runtimeexception", "nullpointerexception",
        "illegalargumentexception", "ioexception", "files", "paths", "path", "scanner",
        "bufferedreader", "printwriter", "regex", "pattern", "matcher", "instant", "localdate",
        "localdatetime", "duration", "bigdecimal", "maven", "gradle", "spring", "junit",
    ),
    "swift": (
        "associatedtype", "precedencegroup", "fallthrough", "rethrows", "nonmutating",
        "fileprivate", "convenience", "required", "autoclosure", "escaping", "sendable",
        "encodable", "decodable", "comparable", "strideable", "sequence", "collection",
        "randomaccesscollection", "taskgroup", "asyncstream", "asyncsequence",
        "checkedcontinuation", "unsafecontinuation", "nonisolated", "isolated", "published",
        "observedobject", "stateobject", "environment", "environmentobject", "bindable",
        "dispatchqueue", "operationqueue", "urlsession", "userdefaults", "filemanager",
        "jsonencoder", "jsondecoder", "keychain", "combine", "publisher", "subscriber",
        "anycancellable", "geometryreader", "navigationstack", "scrollview", "lazyvstack",
        "hstack", "vstack", "zstack", "uikit", "foundation", "xctest",
    ),
    "kotlin": (
        "noinline", "crossinline", "reified", "tailrec", "operator", "infix", "vararg",
        "delegate", "expect", "actual", "typealias", "out", "pair", "triple", "mutableset",
        "sequence", "array", "result", "sharedflow", "mutablestateflow", "mutablesharedflow",
        "channel", "deferred", "job", "supervisorjob", "coroutinescope", "dispatchers", "emit",
        "collect", "map", "filter", "flatmap", "fold", "reduce", "listof", "mutablelistof",
        "mapof", "mutablemapof", "setof", "takeif", "takeunless", "checknotnull",
        "requirenotnull", "require", "check", "error", "todo", "parcelize", "serialization",
        "ktor", "retrofit", "viewmodel", "livedata", "modifier", "column", "row", "box",
        "scaffold", "launchedeffect",
    ),
    "react_native": (
        "useimperativehandle", "uselayouteffect", "usetransition", "usedeferredvalue", "useid",
        "virtualizedlist", "keyboardavoidingview", "imagebackground", "touchablehighlight",
        "touchablewithoutfeedback", "pixelratio", "panresponder", "layoutanimation",
        "usewindowdimensions", "permissionsandroid", "clipboard", "vibration", "nativemodules",
        "nativeeventemitter", "turbomodule", "fabric", "navigationcontainer",
        "createnativestacknavigator", "createbottomtabnavigator", "usefocuseffect", "reanimated",
        "usesharedvalue", "useanimatedstyle", "withtiming", "withspring", "gesturedetector",
        "gesturehandler", "flexdirection", "justifycontent", "alignitems", "alignself",
        "contentcontainerstyle", "onendreached", "hitslop", "refreshing", "onrefresh",
        "initialnumtorender", "windowsize", "removeclippedsubviews", "safearea", "bottomsheet",
        "flashlist", "webview", "svg", "fastimage", "pushnotification", "deeplink", "storybook",
    ),
    "html": (
        "details", "summary", "dialog", "template", "slot", "datalist", "optgroup", "output",
        "progress", "meter", "figure", "figcaption", "mark", "time", "abbr", "cite", "kbd",
        "samp", "var", "sub", "sup", "small", "del", "ins", "caption", "colgroup", "col",
        "tfoot", "dl", "dt", "dd", "address", "bdi", "bdo", "wbr", "track", "embed", "object",
        "param", "noscript", "base", "charset", "viewport", "rel", "target", "download",
        "autocomplete", "autofocus", "readonly", "multiple", "pattern", "minlength", "maxlength",
        "tabindex", "role", "hidden", "draggable", "contenteditable", "spellcheck", "loading",
        "decoding", "srcset", "sizes",
    ),
    "css": (
        "flexdirection", "flexwrap", "flexgrow", "flexshrink", "flexbasis", "justifycontent",
        "alignitems", "alignself", "aligncontent", "placeitems", "placecontent", "gridtemplate",
        "gridarea", "gridcolumn", "gridrow", "minmax", "autofit", "autofill", "subgrid",
        "aspectratio", "objectfit", "objectposition", "boxsizing", "borderbox", "contentbox",
        "zindex", "pointerevents", "userselect", "textalign", "textdecoration", "texttransform",
        "textoverflow", "whitespace", "letterspacing", "lineheight", "fontstyle", "fontweight",
        "fontsize", "backdropfilter", "clippath", "maskimage", "mixblendmode", "willchange",
        "contain", "isolation", "scrollbehavior", "scrollsnap", "overscroll", "clamp", "min",
        "max", "has", "is", "where", "not", "nthchild", "firstchild", "lastchild",
        "focusvisible", "focuswithin", "prefersreducedmotion", "dark", "container", "supports",
        "layer", "import",
    ),
    "go": (
        "fallthrough", "goto", "comparable", "uintptr", "complex", "real", "imag", "rwmutex",
        "once", "cond", "pool", "atomic", "ticker", "timer", "after", "background", "withcancel",
        "withtimeout", "withdeadline", "withvalue", "listenandserve", "handler", "handlerfunc",
        "servemux", "request", "responsewriter", "middleware", "reader", "writer", "closer",
        "readall", "buffer", "builder", "scanner", "filepath", "os", "io", "strings", "bytes",
        "strconv", "regexp", "errors", "flag", "log", "slog", "testing", "benchmark", "fuzz",
        "reflect", "unsafe", "embed", "generics", "bufio", "net", "url", "templates",
    ),
    "rust": (
        "extern", "macro", "cell", "refcell", "rwlock", "btreemap", "btreeset", "vecdeque",
        "linkedlist", "cow", "pin", "unpin", "phantomdata", "sized", "display", "partialeq",
        "eq", "partialord", "ord", "hash", "fromstr", "tryfrom", "tryinto", "intoiterator",
        "asref", "asmut", "deref", "derefmut", "maperr", "andthen", "orelse", "unwrapor",
        "unwraporelse", "filtermap", "flatmap", "fold", "enumerate", "zip", "take", "skip",
        "cloned", "copied", "eprintln", "unreachable", "todo", "dbg", "tokio", "serde",
        "serialize", "deserialize", "asyncstd", "rayon", "clap", "anyhow", "thiserror",
        "clippy", "rustfmt", "miri", "workspace", "feature",
    ),
    "sql": (
        "fetch", "first", "next", "intersect", "except", "merge", "returning", "truncate",
        "sequence", "schema", "database", "constraint", "check", "cascade", "restrict",
        "trigger", "function", "procedure", "savepoint", "transaction", "isolation",
        "serializable", "explain", "analyze", "vacuum", "recursive", "cte", "nullif",
        "greatest", "least", "rownumber", "rank", "denserank", "lag", "lead", "firstvalue",
        "lastvalue", "over", "partition", "window", "rows", "range", "unbounded", "preceding",
        "following", "jsonb", "json", "uuid", "serial", "bigserial", "numeric", "decimal",
        "date", "interval", "extract", "datepart", "substring", "trim", "lower", "upper",
        "concat", "stringagg", "arrayagg", "materialized", "upsert", "conflict", "lock",
        "grant", "revoke",
    ),
}


def _clean_code_words(raw_words: Iterable[str]) -> tuple[str, ...]:
    """Normalize to lowercase ASCII a-z tokens and deduplicate preserving order."""
    cleaned: list[str] = []
    seen: set[str] = set()
    for word in raw_words:
        token = word.strip().lower()
        if not token or not token.isascii() or not token.isalpha():
            continue
        if token not in seen:
            seen.add(token)
            cleaned.append(token)
    return tuple(cleaned)


CODE_WORDS_BY_LANG: dict[str, tuple[str, ...]] = {
    lang: _clean_code_words(_RAW_CODE_WORDS[lang]) for lang in CODE_LANGUAGES
}

CODE_EXTENDED_WORDS_BY_LANG: dict[str, tuple[str, ...]] = {
    lang: tuple(
        token
        for token in _clean_code_words(_RAW_EXTENDED_CODE_WORDS[lang])
        if token not in CODE_WORDS_BY_LANG[lang]
    )
    for lang in CODE_LANGUAGES
}

CODE_FULL_WORDS_BY_LANG: dict[str, tuple[str, ...]] = {
    lang: _clean_code_words(
        (*CODE_WORDS_BY_LANG[lang], *CODE_EXTENDED_WORDS_BY_LANG[lang])
    )
    for lang in CODE_LANGUAGES
}

CODE_WORDS: tuple[str, ...] = _clean_code_words(
    token for lang in CODE_LANGUAGES for token in CODE_WORDS_BY_LANG[lang]
)

CODE_WORD_COUNT: int = len(CODE_WORDS)
