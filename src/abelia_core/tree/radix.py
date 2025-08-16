from typing import Callable, Dict, Optional, Tuple

class Node:
    """Represents a node in the Radix Tree."""
    def __init__(self, path: str = ""):
        self.path: str = path
        self.handlers: Dict[str, Callable] = {}
        self.children: Dict[str, 'Node'] = {}
        self.param_child: Optional['Node'] = None
        self.param_name: Optional[str] = None
        self.wildcard_child: Optional['Node'] = None
        self.is_wildcard: bool = False

    def __repr__(self) -> str:
        return f"Node(path='{self.path}', children={len(self.children)}, param={self.param_name is not None}, wildcard={self.is_wildcard})"

class RadixTree:
    """Radix Tree for routing, supporting static, parameterized, and wildcard routes."""
    def __init__(self):
        self.root = Node()
        self._cache: Dict[str, Dict[str, Optional[Tuple[Callable, Dict[str, str]]]]] = {}

    def insert(self, path: str, method: str, handler: Callable):
        self._cache.clear()
        if not path.startswith('/'):
            path = '/' + path
        
        current = self.root
        segments = path.lstrip('/').split('/')

        for i, segment in enumerate(segments):
            if not segment:
                continue

            if segment.startswith('{') and segment.endswith('}'):
                if current.param_child is None:
                    current.param_child = Node(path=segment)
                current.param_name = segment[1:].strip("}")
                current = current.param_child
            elif segment.startswith('*'):
                if current.wildcard_child is None:
                    current.wildcard_child = Node(path=segment)
                    current.wildcard_child.is_wildcard = True
                current.wildcard_child.handlers[method] = handler
                return # Wildcard terminates the path
            else:
                if segment not in current.children:
                    current.children[segment] = Node(path=segment)
                current = current.children[segment]

        current.handlers[method] = handler

    def search(self, path: str, method: str) -> Optional[Tuple[Callable, Dict[str, str]]]:
        if path in self._cache and method in self._cache[path]:
            return self._cache[path][method]

        current = self.root
        segments = path.lstrip('/').split('/')
        params = {}

        for segment in segments:
            if not segment:
                continue

            if segment in current.children:
                current = current.children[segment]
            elif current.param_child:
                params[current.param_name] = segment
                current = current.param_child
            elif current.wildcard_child:
                wildcard_name = current.wildcard_child.path[1:]
                params[wildcard_name] = '/'.join(segments[segments.index(segment):])
                result = current.wildcard_child.handlers.get(method), params
                if path not in self._cache:
                    self._cache[path] = {}
                self._cache[path][method] = result
                return result
            else:
                if path not in self._cache:
                    self._cache[path] = {}
                self._cache[path][method] = (None, {})
                return None, {}

        if method in current.handlers:
            result = current.handlers[method], params
            if path not in self._cache:
                self._cache[path] = {}
            self._cache[path][method] = result
            return result

        if path not in self._cache:
            self._cache[path] = {}
        self._cache[path][method] = (None, {})
        return None, {}