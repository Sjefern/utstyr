import sys
import site
import os

site.addsitedir('/var/www/utstyr/env/lib/python3.13/site-packages')

sys.path.insert(0, '/var/www/utstyr')

os.chdir('/var/www/utstyr')

os.environ['VIRTUAL_ENV'] = '/var/www/utstyr/env'
os.environ['PATH'] = '/var/www/utstyr/env/bin:' + os.environ['PATH']

from app import app as application
