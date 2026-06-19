'''
Created on April 15, 2017
['A040900050','A040900012','A040900015','A040900003','A040900102','A040900001','A040900011','A040900  <-- kepotong
@author: dimas, x2nie
'''
# from itertools import repeat
# from openerp.exceptions import UserError
# from openerp.tools.translate import _
# from openerp import  models, fields, api
from .uc_master_variable import fixup_var_name
 

# class user_config_osv(models.Model):
    #"""
        #Historically, 
        #this table provides user changeable configuration; thus it was named `user_config`.
        #Why?
        #because, previously, configuration can't be changed by user due the file-configuration is impossible to be reloaded once the server is up (live server).
        #So, we keep the name for backward compatible since we have 50 companies using the name already.
    #"""
#         
    #_name = 'user_config'
    #_description = "This table provides user changeable configuration"
    #_columns = {
        ## 'name': fields.char( 'Variabel', size = 128, readonly=True ),
        ## 'section': fields.char( 'Domain', required = True, size = 128, readonly=True ),
        #'value': fields.char( 'Nilai',size=500), #x2nie 5Mei2017 NOW IT'S UNLIMITED, see postgres doc , size = 100 ),
        ## 'module': fields.char( 'Modul', size = 100, required = True, readonly=True ),
        #'company_id': fields.many2one( 'res.company',  'Depot', required = True, readonly=True),
        ## 'keterangan': fields.char( 'Keterangan' ),      
#         
        #'importnotes': fields.char('Import Notes',readonly = True),
# 
        #'create_uid': fields.many2one('res.users', 'Dibuat oleh',readonly=True),
        #'create_date': fields.datetime('Waktu Pembuatan',readonly=True),
        #'write_uid': fields.many2one('res.users', 'Diupdate oleh',readonly=True),
        #'write_date': fields.datetime('Tanggal update',readonly=True), 
        ## 'central_only'  : fields.boolean('Central Only', help='Set True = user config untuk variable ini hanya berlaku di Central, Set False = user config berlaku juga utk ke depot')       
        #'active' : fields.boolean('Active'),
    #}
#     
    #_order = 'company_id,module,section,name'
#     
    #_sql_constraints = [
        #('name_domain_uniq', 'unique(name,section,module,company_id)', 'Kombinasi Variabel+Domain+Modul+Depot ini sudah ada, harus unik!')
    #]
#         
    #_defaults = {
        #'company_id': lambda *a: 1,
        #'central_only' : lambda *a:False,
        #'active': lambda *a: True,
    #}
# user_config_osv()

    
from odoo import api, fields, models
    
class user_config(models.Model):
    """
    Today, since it required by SCE,
    and because SIOD has 200 variables, distributed on 50 companies ( too large to maintain 10000 rows! )
    we reintroduce a new way to access the `user_config`:
    >>> manage by entity.
    >>> so, either we can maintain :
        1 variable distribution (200 var) in a form, 
        or 
        entire 200 variable specific for per single company in a form.
        NO THING LOST for human eye by this simplification.
    """
    _name = 'user_config'
    _description = "This table provides user changeable configuration"
    _order = 'company_id,module,section,name'
    
    value = fields.Char('Nilai', size = 500, readonly=True)
    company_id = fields.Many2one('res.company', 'Terminal',required=True,readonly=True, default=1)
        
    importnotes = fields.Char('Import Notes',readonly=True)
    
    create_uid = fields.Many2one('res.users', 'Dibuat oleh',readonly=True)
    create_date = fields.Datetime('Waktu Pembuatan', readonly=True)
    write_uid = fields.Many2one('res.users', 'Diupdate oleh',readonly=True)
    write_date = fields.Datetime('Tanggal update', readonly=True)
    active = fields.Boolean('Active', default=True)
    
    var_id = fields.Many2one('user_config.variable', 'Variable ID')
    
    name = fields.Char('Variabel', size = 128, readonly=True)
    section = fields.Char('Domain', size = 128, readonly=True) #required = True, 
    module = fields.Char('Modul', size = 100, readonly=True) #required = True, 
    keterangan = fields.Char('Keterangan')
    
    _sql_constraints = [
         ('name_domain_uniq', 'unique(name,section,module,company_id)', 'Kombinasi Variabel+Domain+Modul+Depot ini sudah ada, harus unik!')
    ]
    
    #related : #<------------------relation make EMPTY value on import without var_id
    # name        = fields.Char(related='var_id.name', store=True, readonly = True, index=True)
    # section= fields.Char(related='var_id.section', store=True, readonly=True, index=True )
    # module= fields.Char( related='var_id.module', store=True, readonly=True, index=True )
    # keterangan= fields.Char( related='var_id.keterangan', store=True, readonly=True )
    
    # real fields:
    # value= fields.Char(related='var_id.value', store=True )
    # company_id= fields.Many2one( 'res.company',  'Depot', required = True, readonly=True)
    
    #compute version # <---------------compute always called, generates empty values while `var_id` is None
    # name        = fields.Char(compute='_compute_variabled', string='Variabel', store=True, readonly = True, index=True)
    # section= fields.Char(compute='_compute_variabled', store=True, readonly=True, index=True )
    # module= fields.Char( compute='_compute_variabled', store=True, readonly=True, index=True )
    # keterangan= fields.Char( compute='_compute_variabled', store=True, readonly=True )
    # @api.one
    # @api.depends('var_id')    
    # def _compute_variabled(self):
        # if self.var_id:
            # self.name = self.var_id.name
            # self.section = self.var_id.section
            # self.module = self.var_id.module
            # self.keterangan = self.var_id.keterangan
    
    # @api.onchange('var_id')
    # def _onchange_type(self): 
        # 'not needed, because fields.related will be automatic filled
        # if self.var_id:
            # self.name = self.var_id.name
            # self.section = self.var_id.section
            # self.module = self.var_id.module
            # self.keterangan = self.var_id.keterangan
    
    
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            print('UC.create|0 vals=',vals)
            available = set(vals.keys() )
            # must = ['var_id', 'company_id']
            # hmust = set( must )
            constraint = ['name','section','module']
            hconstraint = set( constraint )
            
            
            #1. isi var_id,jika ada 'name','section','module' 
            if 'var_id' not in vals and hconstraint <= available:
                lookfor = [(k,'=', vals[k]) for k in constraint]
                var = self.env['user_config.variable'].search( lookfor )
                if var.ids:
                    vals['var_id'] = var[0].id
            available = set(vals.keys() )
            print('UC.create|1 vals=',vals)
            
            #2. isi 'name','section','module', jika ada var_id,
            if 'var_id' in vals and hconstraint & available != hconstraint:
                var = self.env['user_config.variable'].browse( vals['var_id'] )
                for k in constraint:
                    vals[k] = var[k]
            available = set(vals.keys() )
            print('UC.create|2 vals=',vals)
    
            # if hconstraint.isdisjoint(available) and hmust <= available:
                # get the constraint fields
                # var = self.env['user_config.variable'].browse( vals['var_id'] )
                # for k in constraint:
                    # vals[k] = var[k]
                    
            # ensure the name is ascii
            for key in ['name', 'section', 'module']:
                if key in vals: 
                    vals[key] = fixup_var_name(vals[key])      
                    
            #2. belokkan ke write jika sudah ada, jangan error, jangan duplikat        
            uniques = constraint + ['company_id']
            if set(uniques) <= available: # Test whether every element in the must is in keys.
                # domain = []
                # for f in must:
                    # domain.append( tuple([f, '=', vals[f] ]) )
                domain = [ (f, '=', vals[f] )   for f in uniques    ]
                ids = self.search(domain)
                if ids:
                    print('UC.create|... ids=',ids)
                    ids.write(vals)
                    return ids
                    
        res = super(user_config, self).create(vals_list)
        return res
    
    # @api.multi
    # def write(self, vals):        
        # '''ensure the name is ascii'''
        # for key in ['name', 'section', 'module']:
            # if key in vals: 
                # vals[key] = fixup_var_name(vals[key])               
        # return super(user_config, self).write(vals)    
    
    @api.model
    def get_value(self, section, variable, comp_id = 1):
        res_conf = self.search([('section', '=', section), ('variable', '=', variable)])
        
        for data in res_conf:
            value = data.value
        
        return value
