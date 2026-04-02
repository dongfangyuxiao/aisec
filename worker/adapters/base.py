class BaseAdapter:
    engine_name = "base"

    def run(self, task, asset=None):
        raise NotImplementedError
