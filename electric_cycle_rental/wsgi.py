
"""
WSGI config for electric_cycle_rental project.

It exposes the WSGI callable as a module-level variable named ``application``.
"""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'electric_cycle_rental.settings')

application = get_wsgi_application()
