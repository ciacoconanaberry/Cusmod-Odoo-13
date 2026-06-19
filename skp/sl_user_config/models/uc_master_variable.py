from odoo import  models, fields, api
from itertools import repeat
from odoo.exceptions import UserError
from odoo.tools.translate import _

def fixup_var_name(name):
    "return `name` just like field's name: lowercased."
    name = name.lower().replace(' ','_')
    result = ''
    #map to ascii:
    import string
    oke = string.ascii_lowercase + string.digits + '_'
    for c in name:
        if c in oke:
            result += c
    return result


class user_config_master(models.Model):
    _name = "user_config.variable"
    _description = "Master Variable of User Config" 
    
    name            = fields.Char('Variable', size = 128, required = True)
    section         = fields.Char('Domain', size = 128, required = True)
    module          = fields.Char('Modul', size = 100, required = True)
    
    def_value       = fields.Char('Default Nilai', required = True) #x2nie 5Mei2017 NOW IT'S UNLIMITED, see postgres doc, size = 100, required = True)
    def_boolean      = fields.Boolean(compute='_compute_defs', inverse='_inverse_defs', string='Default Nilai')
    def_integer      = fields.Integer(compute='_compute_defs', inverse='_inverse_defs', string='Default Nilai')
    def_float      = fields.Float(compute='_compute_defs', inverse='_inverse_defs', string='Default Nilai')
    
    
    keterangan      = fields.Char( 'Keterangan')
    importnotes     = fields.Char('Import Notes',readonly = True)
    
    field_attr      = fields.Char('Field Attribute', help="Dalam format dictionary. e.g: {'required': True, 'digits':(10,6)}")
    
    active          = fields.Boolean('Active', default = True)
    data_type       = fields.Selection(selection=[('char', 'Char'),
                                                    ('integer', 'Integer'),
                                                    ('float', 'Float'),
                                                    ('boolean', 'Boolean')
                                                    ], string='Type Data' , required = True, default="char")
    central_only    = fields.Boolean('Central Only?', help='Set True = user config untuk variable ini hanya berlaku di Central, Set False = user config berlaku juga utk ke depot')

    _sql_constraints = [
       ('user_config_master_uniq', 'unique (name,section,module)', 'Variable, Domain, Module harus Unik !'),
    ]
    
    
    @api.model_create_multi
    def create(self, vals_list):
        '''ensure the name is ascii'''
        for vals in vals_list:
            for key in ['name', 'section', 'module']:
                if key in vals: 
                    vals[key] = fixup_var_name(vals[key])               
        return super(user_config_master, self).create(vals_list)    
        
    #@api.multi
    def write(self, vals):        
        '''ensure the name is ascii'''
        for key in ['name', 'section', 'module']:
            if key in vals: 
                vals[key] = fixup_var_name(vals[key])               
        return super(user_config_master, self).write(vals)

        
    #@api.one
    @api.depends('def_value', 'data_type')    
    def _compute_defs(self):
        # self.def_boolean = True if (self.data_type == 'boolean' and bool(int(float(self.def_value or '0'))) ) else False
        self.def_boolean = (self.data_type == 'boolean' and bool(int(float(self.def_value or '0'))) ) and True or False
        self.def_integer = int(float(self.def_value or '0')) if self.data_type == 'integer' else 0
        self.def_float = float(self.def_value or '0.0') if self.data_type == 'float' else 0.0
            
    #@api.one
    @api.depends('data_type')    
    def _inverse_boolean(self):
        if self.data_type == 'boolean':
            self.def_value = '1' if self.def_boolean == True else '0' 
            
    #@api.one
    @api.depends('data_type')    
    def _inverse_integer(self):
        if self.data_type == 'integer':
            self.def_value = str(self.def_integer or '0')
            
    #@api.one
    @api.depends('data_type')    
    def _inverse_float(self):
        if self.data_type == 'float':
            self.def_value = str(self.def_float or '0.0')
            
            
    @api.onchange('data_type', 'def_boolean', 'def_integer', 'def_float')
    def onchange_sub_model_object_value_field(self):
        if self.data_type  == 'boolean':
            self.def_value = '1' if self.def_boolean == True else '0' 
        elif self.data_type  == 'float':
            self.def_value = str(self.def_float or '0.0')
        elif self.data_type == 'integer':
            self.def_value = str(self.def_integer or '0')            

    #@api.one
    @api.depends('data_type')    
    def _inverse_defs(self):
        "do nothing here, due def_value is already filled by on_change"
        pass #avoid auto-reaonly
        
        
        
    #def _update_reified_xml(self, cr, uid, ids=None, context={}):
        #''' 
            #This function called once when THIS MODULE was installed. 
            #Purpose: reconstruct reified Field for XML
        #'''        
        #self.env['res.company']._update_company_user_config_view(context)
        #self._update_variable_user_config_view(cr, uid, context)
        #return True    

