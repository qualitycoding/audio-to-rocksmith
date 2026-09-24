"""Validate every Rocksmith2014.NET instrumental XML fixture against tests/schema/instrumental.xsd,
and check that deliberately broken copies are rejected. Usage: python validate.py <Rocksmith2014.NET checkout>"""
import sys, glob, copy, json
from lxml import etree
schema = etree.XMLSchema(etree.parse("tests/schema/instrumental.xsd"))
files = sorted(f for f in glob.glob(sys.argv[1] + "/tests/**/*.xml", recursive=True) if etree.parse(f).getroot().tag == "song")
res = {"positive": {}, "negative": {}}
for f in files:
    ok = schema.validate(etree.parse(f))
    res["positive"][f.split("/tests/")[1]] = ok or str(schema.error_log.last_error)
base = etree.parse(files[0])
def mutate(name, fn):
    t = copy.deepcopy(base); fn(t.getroot()); ok = schema.validate(t)
    res["negative"][name] = "rejected" if not ok else "WRONGLY ACCEPTED"
mutate("note without string", lambda r: r.find(".//notes/note").attrib.pop("string"))
mutate("note fret = 25", lambda r: r.find(".//notes/note").set("fret", "25"))
mutate("note string = 6", lambda r: r.find(".//notes/note").set("string", "6"))
mutate("unknown element under song", lambda r: r.append(etree.Element("bogus")))
mutate("missing ebeats", lambda r: r.remove(r.find("ebeats")))
mutate("level without anchors", lambda r: r.find(".//levels/level").remove(r.find(".//levels/level/anchors")))
mutate("phrase without name", lambda r: r.find(".//phrases/phrase").attrib.pop("name"))
mutate("time not numeric", lambda r: r.find(".//ebeats/ebeat").set("time", "abc"))
print(json.dumps(res, indent=1))
