class State:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(State, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        self.state = {
            "icon_path": "",
            "font_family": ""
        }

    def get(self, key):
        return self.state.get(key)

    def set(self, key, value):
        self.state[key] = value
