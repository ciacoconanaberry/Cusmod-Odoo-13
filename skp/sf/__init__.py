__all__ = [ #exported
    'EGO_DOMAIN', #to ask with, of what domain is used by field.Selection
    '_selection_field_get',
    # '_selection_field_set',
    'SelectionFieldProvider', #class of virtual sf
    'selection', # instance of virtual sf
    ]
    
from .sf_provider import *
selection = SelectionFieldProvider('sl.selection_field') #global variable init
from . import models
from . import wizards

