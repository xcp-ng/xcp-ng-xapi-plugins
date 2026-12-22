class ConfigParser(object):
    def __init__(self, defaults=None):
        self._defaults = {} if defaults is None else defaults
        self._sections = {}

    def sections(self):
        raise Exception('Mock me!')

    def read(self, filepath):
        raise Exception('Mock me!')

    def write(self, filepath):
        raise Exception('Mock me!')

    def has_section(self, section_name):
        return section_name in self.sections()

    def has_option(self, section_name, field_name):
        try:
            self._sections[section_name][field_name]
            return True
        except Exception:
            return False

    def get(self, section_name, field_name, raw=False):
        return self._sections.get(section_name, {}).get(field_name, self._defaults.get(field_name))

    def set(self, section_name, field_name, value):
        self._sections[section_name][field_name] = value
