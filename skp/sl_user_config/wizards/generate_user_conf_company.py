from odoo import  models, fields, api
# from ..models.selection_field import _selection_field_get
# from openerp.addons.wizard.parsingutil3 import _default_company
import time
from odoo import _

class generate_user_conf_company(models.TransientModel):
    _name       = 'generate.user.conf.company'
    
    company_id = fields.Many2one('res.company', 'Terminal', required=True)
    
    # _defaults = {
    #     # 'company_id'                : _default_company,
    # }
    
    
    def execute(self):
        # data = self.browse(self._cr, uid, ids)[0]
        
        user_conf_obj = self.env['user_config.variable']
        ids_user_conf = user_conf_obj.search([])
        
        
        for id_ in ids_user_conf:
            data_user_conf = id_.read(['name', 'section', 'module', 'importnotes', 'keterangan', 'def_value'])[0]
    
            data_user_conf['company_id'] = self.company_id.id
            data_user_conf['value'] = data_user_conf['def_value']
            data_user_conf.pop('id')
            data_user_conf.pop('def_value')
             
            ## checkandcreate kpi
            domain = [('company_id', '=', self.company_id.id),('module', '=', data_user_conf['module']), ('section', '=', data_user_conf['section']), ('name', '=', data_user_conf['name'])]
            user_conf = self.env['user_config']
            user_conf_exist = user_conf.search(domain)
            if user_conf_exist:
                data_user_conf.pop('value') #! No need reset the value to default
                user_conf_exist.write(data_user_conf)
                id_user_conf_ = user_conf_exist[0]
                
            else:
                id_user_conf_ = user_conf.create(data_user_conf)
            
            print(id_user_conf_)  
        #self.write(cr, uid, ids, {'info':'Proses Berhasil!'})

        
        return id_user_conf_
    

