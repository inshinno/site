keep_wrapper_keys = ['sublayers']

class DictWrapper(dict):
    def __init__(self, dict1: dict, dict2: dict):
        self.dict1 = dict1
        self.dict2 = dict2

    def __getitem__(self, key):
        if key not in self.dict1 and key not in self.dict2:
            raise KeyError(key)
        
        if key in self.dict1 and key in self.dict2:
            if isinstance(self.dict1[key], dict) and isinstance(self.dict2[key], dict):
                return DictWrapper(self.dict1[key], self.dict2[key])

        if key in self.dict1:
            if isinstance(self.dict1[key], dict):
                if key in keep_wrapper_keys:
                    return DictWrapper(self.dict1[key], {})
                else:
                    return self.dict1[key] | { '_parent': 0 }
            
            return self.dict1[key]
        
        else:
            if isinstance(self.dict2[key], dict):
                if key in keep_wrapper_keys:
                    return DictWrapper({}, self.dict2[key])
                else:
                    return self.dict2[key] | { '_parent': 1 }
            
            return self.dict2[key]

    def __setitem__(self, key, value):
        if key in self.dict1:
            self.dict1[key] = value
        else:
            self.dict2[key] = value

    def __delitem__(self, key):
        if key in self.dict1:
            del self.dict1[key]
        elif key in self.dict2:
            del self.dict2[key]
        else:
            raise KeyError(key)

    def __contains__(self, key):
        return key in self.dict1 or key in self.dict2

    def __iter__(self):
        yield from self.dict1
        yield from self.dict2

    def __len__(self):
        return len(self.dict1) + len(self.dict2)

    def get(self, key, default=None):
        if key in self:
            return self[key]
        else:
            return default

    def setdefault(self, key, default=None):
        if key not in self:
            self[key] = default
        return self[key]

    def update(self, other):
        for k, v in other.items():
            self[k] = v

    def keys(self):
        return iter(self)

    def values(self):
        for k in self:
            yield self[k]

    def items(self):
        for k in self:
            yield (k, self[k])
