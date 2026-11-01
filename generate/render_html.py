"""generate.render_html - the interactive catalogue page: templates/catalogue.html with the records and the cross-machine text filled in."""
import html as htmllib, json, os
from generate.common import *

def build(ms):
    data = json.dumps([dict(m, files=[os.path.basename(f) for f in files_for(m)]) for m in ms])
    cross = htmllib.escape(template('cross_machine.md'), quote=False)
    return template('catalogue.html').replace('@@DATA@@', data).replace('@@CROSS@@', cross)
