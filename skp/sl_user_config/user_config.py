'''
Created on Apr 16, 2017

@author: x2nie
'''

class user_config(object):
    "Just similar as ConfigConf"
    
    #LATER
    # _dbs = {} #container per dbname
    # _module = 'sl_core'
    
    #def __contains__(self, item):
        #""" Test whether ``item`` (section name) is available.
        #"""
        #if isinstance(item, basestring):
            #return item in self._fields
    
    def get(self, cr, section, name=None, company_id=1):
        """ 
            it is replacement of pn2_conf_c.get(cr, [section,name])
            @sample usage:
                yesno = self._conf(cr, 'shipment', 'enforceshipmentrequest')
                yesno = self._conf(cr, ['shipment', 'enforceshipmentrequest'] )
        """
        if type(section) == list:
            section, name = section[:2]
            
        if not name:
            return self._get_section(cr, section)
        
        #LATER Optimization: chace
        # if not cr.dbname in self._dbs:
            # self._dbs[cr.dbname] = {}
            
        # db = self._dbs[cr.dbname]
        
        cr.execute( '''SELECT value 
            FROM user_config 
            WHERE section= lower(%s) AND name= lower(%s) 
                AND company_id= %s ''', (section, name, company_id) )
                
        rowcount = cr.rowcount
        if not rowcount:
            return None #<----------------------- EXIT
            
        value=cr.fetchone()
        if value:
            finalvalue = value[0]
        # 25 maret 2016 by adhim -> akses user config ke file config.conf ditutup
        #else: 
            #finalvalue = self.user_conf[params[1]][params[2]] #eval( 'self.user_conf[params[0]][params[1]]'  )
        return finalvalue #always return string here.
            

    def as_selection(self, cr, section):
        "return for selection: [(k,v)...]"
        #LATER
        # if not cr.dbname in self._dbs:
            # self._dbs[cr.dbname] = {}
            
        # db = self._dbs[cr.dbname]
        
        cr.execute( '''SELECT name, value 
            FROM user_config 
            WHERE section= %s 
                AND company_id= 1 ''', (section,) )
                
        rowcount = cr.rowcount
        if not rowcount:
            return None #<----------------------- EXIT
            
        vals = []
        for row in cr.fetchall():
            k,v = row[:2]
            vals.append(tuple([k,v]))
        return vals

    def _get_section(self, cr, section):
        # LATER
        # if not cr.dbname in self._dbs:
            # self._dbs[cr.dbname] = {}
            
        # db = self._dbs[cr.dbname]
        
        cr.execute( '''SELECT name, value 
            FROM user_config 
            WHERE section= %s 
                AND company_id= 1 ''', (section,) )
                
        rowcount = cr.rowcount
        if not rowcount:
            return None #<----------------------- EXIT
            
        vals = {}
        for row in cr.fetchall():
            k,v = row[:2]
            vals[k] = v
        return vals

            
