from typing import List, Tuple

class _Repo:
    id: str

class Repos:
    def enableRepo(self, repos: str) -> int: ...
    def disableRepo(self, repos: str) -> int: ...
    def listEnabled(self) -> List[_Repo]: ...

class Ts:
    def check(self) -> int: ...
    def order(self) -> int: ...

class Package:
    name: str
    version: str
    release: str
    summary: str
    changelog: List[Tuple[int, str, str]]  # (date, author, description)
    url: str
    size: str
    license: str

class Preconf:
    debuglevel: int
    plugins: bool

class YumBase:
    repos: Repos
    preconf: Preconf
    ts: Ts
    def doPackageLists(self, pkgnarrow: str) -> List[Package]: ...
    def initActionTs(self) -> None: ...
    def populateTs(self, keepold: int) -> int: ...
