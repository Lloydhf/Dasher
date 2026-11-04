"""Rebuild the editable lobby and Crystal Run pilot. Python standard library only."""
from maps import courses
from themes import register_config
from validate_maps import validate
import build

if __name__=='__main__':
    register_config(courses())
    result=validate()
    build.build()
    print('Map checks passed:',result['checks'])
