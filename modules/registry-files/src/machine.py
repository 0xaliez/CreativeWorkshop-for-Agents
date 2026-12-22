"""registry@1: every block, its contract, and the one thing that implements it.

One utility, one implementation: a second tool or recipe for a utility that is already
covered adds nothing, so it is reported as a problem and ignored.

Reads three kinds of files and nothing else:
  spec/capabilities/**.yaml      contracts
  providers/*/machine.yaml       native implementations (bindings)
  recipes/**.yaml                composed implementations, or new blocks
"""
import difflib
import glob
import os

import yaml


class Registry:
    def __init__(self, spec_dir, providers_dir, recipes_dir):
        self.types = _load(os.path.join(spec_dir, "media-types", "types.yaml"))["types"]
        self._blocks = {}
        self.problems = []
        for path in sorted(glob.glob(os.path.join(spec_dir, "capabilities", "**", "*.yaml"), recursive=True)):
            self._add_capability(_load(path))
        for path in sorted(glob.glob(os.path.join(providers_dir, "*", "machine.yaml"))):
            self._add_provider(path, _load(path))
        for path in sorted(glob.glob(os.path.join(recipes_dir, "**", "*.yaml"), recursive=True)):
            try:
                recipe = _load(path)
            except (OSError, UnicodeError, yaml.YAMLError) as exc:
                self.problems.append(f"{path}: cannot read: {exc}")
                continue
            self._add_recipe(path, recipe, recipes_dir)
        self._levels = {}
        for block_id in self._blocks:
            self._blocks[block_id]["level"] = self._level(block_id, ())

    # ------------------------------------------------------------ registry@1

    def blocks(self):
        return sorted(self._blocks.values(), key=lambda b: b["id"])

    def block(self, block_id):
        return self._blocks.get(block_id.split("@")[0])

    def media_type(self, name):
        return self.types.get(name)

    def type_for_file(self, path):
        ext = os.path.splitext(path)[1].lstrip(".").lower()
        for name, spec in self.types.items():
            if ext in spec.get("extensions", []):
                return name
        return None

    def resolve(self, name, current_type):
        """Full id, or a short name resolved in the home domain of the type flowing through."""
        name = name.split("@")[0]
        if name in self._blocks:
            return name, []
        home = (self.types.get(current_type) or {}).get("home")
        if home and f"{home}.{name}" in self._blocks:
            return f"{home}.{name}", []
        if f"media.{name}" in self._blocks:
            return f"media.{name}", []
        fitting = [b["id"] for b in self.blocks() if _primary(b["inputs"])[1] in (current_type, "Any")]
        short = {f.split(".", 1)[1]: f for f in fitting}
        close = difflib.get_close_matches(name, list(short) + fitting, n=5, cutoff=0.4)
        unique = list(dict.fromkeys(short.get(c, c) for c in close))
        return None, unique or fitting[:8]

    def search(self, text="", input_type=None, output_type=None):
        aliases = {"jpg": "jpeg", "tif": "tiff"}
        terms = text.lower().replace(".", " ").split()
        if len(terms) == 4 and terms[0] == "convert" and terms[2] in ("to", "into"):
            terms = terms[1:]
        words = [aliases.get(w, w) for w in terms if w not in ("a", "an", "the", "to", "into", "from")]
        source = terms[0] if len(terms) == 3 and terms[1] in ("to", "into") else None
        found = []
        for b in self.blocks():
            incoming = _primary(b["inputs"])[1]
            if input_type and incoming not in (input_type, "Any"):
                continue
            result = _primary(b["outputs"])[1]
            if output_type and result != output_type and not (result == "Any" and input_type == output_type):
                continue
            haystack = f"{b['id']} {b['summary']}".lower()
            formats = {aliases.get(f, f) for f in b["settings"].get("format", {}).get("enum", [])}
            score = sum(w in haystack or w in formats for w in words)
            if score or not terms:
                accepts = source in self.types.get(incoming, {}).get("extensions", [])
                target = bool(words) and words[-1] in formats
                converts = target and "convert" in b["id"].split(".")
                found.append((-score, not accepts, not converts, not (accepts and target),
                              b["level"] if accepts else 0, b["id"], b))
        return [b for *_, b in sorted(found)]

    # ------------------------------------------------------------ loading

    def _add_capability(self, c):
        self._blocks[c["capability"]] = {
            "id": c["capability"], "version": c["version"], "summary": c["summary"],
            "inputs": c["inputs"], "outputs": c["outputs"], "settings": c.get("settings") or {},
            "deterministic": c.get("deterministic", True), "defined_by": "spec",
            "implementations": []}

    def _add_provider(self, path, m):
        if m.get("kind") != "provider":
            return
        for binding in (m.get("bindings") or []):
            block_id, _, major = binding.partition("@")
            block = self._blocks.get(block_id)
            if block is None or block["version"].split(".")[0] != major:
                self.problems.append(f"{m['machine']}: binds {binding}, which is not in spec/")
                continue
            if block["implementations"]:
                self.problems.append(f"{m['machine']}: {block_id} is already covered; "
                                     "bind only utilities nothing covers yet")
                continue
            block["implementations"].append({
                "kind": "provider", "machine": m["machine"], "dir": os.path.dirname(path),
                "manifest": m, "status": m.get("status", "experimental"), "version": m.get("version"),
                "upstream_version": (m.get("upstream") or {}).get("version")})

    def _add_recipe(self, path, r, recipes_dir):
        if not _well_formed(r):
            self.problems.append(f"{path}: a recipe needs its inputs, its outputs and its steps")
            return
        block_id = r.get("recipe")
        expected = os.path.relpath(path, recipes_dir)[:-len(".yaml")].replace(os.sep, ".")
        if block_id != expected:
            self.problems.append(f"{path}: 'recipe: {block_id}' should be '{expected}' (it comes from the path)")
            return
        impl = {"kind": "recipe", "path": path, "status": r.get("status", "experimental"),
                "version": r.get("version"), "steps": r.get("steps", [])}
        inputs, outputs = _recipe_ports(r)
        existing = self._blocks.get(block_id)
        if existing:   # a recipe that composes a contract from spec/
            if existing["implementations"]:
                self.problems.append(f"{path}: {block_id} is already covered; a recipe adds nothing here")
                return
            given = _primary(inputs)[1], _primary(outputs)[1]
            if (_primary(existing["inputs"])[1], _primary(existing["outputs"])[1]) != given:
                self.problems.append(f"{path}: ports {given[0]} → {given[1]} don't match the contract of {block_id}")
                return
            existing["implementations"].append(impl)
            return
        self._blocks[block_id] = {
            "id": block_id, "version": r.get("version", "0.1.0"), "summary": r.get("summary", ""),
            "inputs": inputs, "outputs": outputs,
            "settings": {}, "deterministic": True, "defined_by": "recipe", "implementations": [impl]}

    def _level(self, block_id, stack):
        """Pyramid level: 1 for atoms, 1 + the highest level inside for recipes."""
        if block_id in self._levels:
            return self._levels[block_id]
        block = self._blocks.get(block_id)
        if block is None or block_id in stack:
            return 0
        if any(i["kind"] == "provider" for i in block["implementations"]):
            level = 1
        else:
            level, current = 0, _primary(block["inputs"])[1]
            recipe = next((i for i in block["implementations"] if i["kind"] == "recipe"), None)
            steps = (recipe or {}).get("steps", [])
            for item in ([s["use"] for s in steps.values()] if isinstance(steps, dict) else steps):
                name = item if isinstance(item, str) else next(iter(item))
                inner, _ = self.resolve(name, current)
                if inner is None:
                    break
                level = max(level, self._level(inner, stack + (block_id,)))
                out_type = _primary(self._blocks[inner]["outputs"])[1]
                if out_type != "Any":
                    current = out_type
            level += 1
        self._levels[block_id] = level
        return level


def _recipe_ports(r):
    """A chain has one input and output, named after their types; a graph names its own, first one primary."""
    if "input" in r:
        return ({r["input"].lower(): {"type": r["input"], "primary": True}},
                {r["output"].lower(): {"type": r["output"], "primary": True}})
    def ports(types):
        return {name: {"type": kind, **({"primary": True} if i == 0 else {})} for i, (name, kind) in enumerate(types.items())}
    return ports(r["inputs"]), ports({name: out["type"] for name, out in r["outputs"].items()})


def _well_formed(r):
    """Whether a recipe has the parts the registry reads: a chain of steps, or a graph of named ones."""
    if not isinstance(r, dict):
        return False
    steps = r.get("steps")
    if "input" in r:
        return (isinstance(r["input"], str) and isinstance(r.get("output"), str) and isinstance(steps, list)
                and all(isinstance(s, str) or isinstance(s, dict) and len(s) == 1 for s in steps))
    inputs, outputs = r.get("inputs"), r.get("outputs")
    return (all(part and isinstance(part, dict) for part in (inputs, outputs, steps))
            and all(isinstance(o, dict) and "type" in o for o in outputs.values())
            and all(isinstance(s, dict) and "use" in s for s in steps.values()))


def _primary(ports):
    for name, port in ports.items():
        if port.get("primary"):
            return name, port["type"]
    name = next(iter(ports))
    return name, ports[name]["type"]


def _load(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def create(config, deps):
    return Registry(config["spec_dir"], config["providers_dir"], config["recipes_dir"])
