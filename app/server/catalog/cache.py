import abc
from typing import Generic, TypeVar


K = TypeVar('K')
V = TypeVar('V')


class Cache(Generic[K, V]):
    def __init__(self):
        self.map: dict[K, V] = {}
        self.mtime: dict[K, int | float] = {}
        self.valid_counter: int = 0
        self.validate_at: int = 512

    def check_time(self, _: K) -> int | float | None:
        # Default implementation, never expires after being loaded
        return 1
    
    @abc.abstractmethod
    def update(self, key: K) -> V:
        return {}
    
    def validate(self):
        for key in self.map.keys():
            if not self.check_time(key):
                del self.map[key]

    def get(self, key):
        self.valid_counter += 1
        if self.valid_counter % self.validate_at == 0:
            self.validate()
        
        def none():
            if key in self.map:
                del self.map[key]
            return None

        if key not in self.map or not self.map[key]:
            time = self.check_time(key)
            if not time:
                return none()

            data = self.update(key)
            if not data:
                return none()
            
            self.mtime[key] = time
            self.map[key] = data
            return data
        
        else:
            data = self.map[key]

            time = self.check_time(key)
            if not time:
                return none()
            
            if self.mtime[key] < time:
                data = self.update(key)
                if not data:
                    return none()
                
                self.mtime[key] = time
                self.map[key] = data

            return data


class Spool(Cache[K, V]):
    def __init__(self):
        super().__init__()
        self.validate_at = 32

    def validate(self):
        # get the spool prepared for placing a new item
        while len(self.map) > 32:
            for k in self.map.keys():
                del self.map[k]
                del self.mtime[k]
                break # delete one k-v pair in one while-cycle

        super().validate()

