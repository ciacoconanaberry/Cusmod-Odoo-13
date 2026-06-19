'''
Created on Apr 11, 2012
Last update Apr 18 2017

@author: x2nie
'''

# from openerp import pooler <-- pooler is deprecated
EGO_DOMAIN = 'ego_Domain' #used to ask the function of what `domain` is currently used

class SelectionFieldProvider(object):
    "Class ini utk dipanggil dari module manapun. \
     Class ini sbg pengganti pn2.partner. \
     disini tidak mempedulikan format args dan jumlah argumen \
     hanya akan mempedulikan nama dari fungsi \
     lihat sl_core.selection"
    
    def __init__(self, selection_model='sl.selection_field'):
        """
        this constructor doesn't require the model to be actually existed, 
        event the real `sl.selection_field` will call this instance.
        So, we only store the model's name here.
        """
        self.selection_model = selection_model
        
    def register(self,method,methodname=None):
        "mendaftarkan method baru, utk menjadi member pada class ini"
        if not methodname: #jika tidak diberikan alias, pakai saja nama fungsi sbgmna deklarasi fungsi
            methodname = method.__name__        
        object.__setattr__(self,methodname,method)
                        
    def __getattr__(self, attr):
        if attr.startswith('_domain_'):
            attr2 = attr[8:]
            #print "gottin' >>",attr2
            def fetchdomain(self2, cr=None, uid=None, context = {} ):
                if context.get(EGO_DOMAIN, None) == EGO_DOMAIN:
                    return attr2 #used by such synchronizer, about what `domain` is currently used
                    
                if cr is None and uid is None:
                    cr = self2._cr
                    uid = self2._uid
                    # context = self2._context
                return _selection_field_get(self2,model=self.selection_model, domain=attr2)
            return fetchdomain
        
        # return [('','/')] 
        # it is beutiful to know what happed,
        # so, let error raised when attr not found 
    
    
def _selection_field_get( self, domain='',model='sl.selection_field',shortcut='shortcut',name='name',domain_search=None,context = {} ):
    "default implementation"
    # result = [('','/')] #default for empty
    result = []  if domain != 'domain' else [('domain','Domain')] #'domain' is needed for first time    obj = self.pool.get( model )
    where = domain_search or [( 'domain', '=', domain )] #salah satu yg tersedia
    # fields = shortcut == name and [name] or [shortcut, name]    
#    print (where)
    obj = self.env[model]
    ids = obj.search( where )    
    if ids:
        fields = [shortcut, name]        
        res = ids.read(fields)
        # data = [( r[shortcut], r[name] ) for r in res]
        # if data: result.extend(data)
        for r in res:
            data = ( r[shortcut], r[name] ) 
#            print (data)
            if data not in result:
                result.append(data)
#    print ('>>>>>>>-->',domain,'====',self._name,result)
    return result    