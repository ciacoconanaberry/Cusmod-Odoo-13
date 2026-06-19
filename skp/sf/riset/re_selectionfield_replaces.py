import re
from re import search, match



mts = '''from openerp.addons.sl_core import _selection_field_get
from openerp.addons.sl_core import _selection_field_get #,_selection_field_set 
        'produk'        : fields.selection(_produk_get, 'Jenis Produk',size=100,required=True),
        'variable'      : fields.Selection(_variable_get, 'Variable',size=100,required=True), 
        'woles'      : fields.Selection (_variable_get , 'Variable',size=100,required=True), 
        'kind'      : fields.Selection ( _variable_get , 'Variable',size=100,required=True),         
        'variable'      : fields.Selection(not_variable_get, 'Variable',size=100,required=True), 
        
    def _produk_get( self, cr, uid, context = {} ):
        return _selection_field_get(self, cr, uid, domain = 'produk' )
    
    def _variable_get( self, cr, uid, context = {} ):
        return _selection_field_get(self, cr, uid, domain = 'variable' )     

        'levelspbu': fields.related('no_spbu','level', type='selection', selection=_levelspbu_get,
            string='Level PTM',store=True , size = 32, readonly=True),
        'region': fields.related('no_spbu','region', type='selection', selection=_region_get,
            string='Region',store=True , size = 32, readonly=True),
        'maxmt': fields.related('no_spbu','maxmt', type='selection',  selection= _klmt_get,
            string='Maks. MT', size = 10),        
        '''.split('\n')

# Fdata = """(fields\.[Ss]election\s*\((_\w+_get)\s*,  )"""
Fdata = """(fields\.[Ss]election\s*\(\s*(_(\w+)_get)\s*,)"""
print 'pattern=', `Fdata`
pat_fieldsSelection = re.compile(Fdata)   

Fdata = """(selection\s*=\s*(_(\w+)_get)\s*,)"""
print 'pattern=', `Fdata`
pat_selection = re.compile(Fdata)   

Fdata = """^\s*def\s+(_(\w+)_get)\s*\("""
print 'pattern=', `Fdata`
pat_def = re.compile(Fdata)   

Fdata = """^\s*return\s+_selection_field_get\s*\("""
print 'pattern=', `Fdata`
pat_return = re.compile(Fdata)   

#from openerp.addons.sl_core import _selection_field_get 
Fdata = """^from\s+openerp\.addons\.sl_core\s+import\s+(_selection_field_get)"""
print 'pattern=', `Fdata`
pat_from = re.compile(Fdata)   


for mt in mts:
    print 'find on', `mt`
    m = pat_selection.search(mt)      # No match as "o" is not at the start of "dog".
    if m:
        # print 'FOUNDED:', "%s%s%s" % (m.string[: m.start(2) ], 'sf._domain_%s' % m.group(3), m.string[ m.end(2): ])
        print '\t group:', m.groups()
        print '\t found:', `m.string[ m.start() : m.end() ]`
        print '\t got:', `m.group(1)`
        print '\t get1:', `m.group(2)`
        print '\t get3:', `m.group(3)`
    else:    
        print '\tsearch failed'        

def stringify(line):
    m = pat_fieldsSelection.search(line)
    if m:
        # toreplace = m.string[ m.start() : m.end() ]
        # replacement = "user_config.get(cr, %s, %s)" % (m.group(2), m.group(3))
        # return line.replace(toreplace, replacement)
        return "%s%s%s" % (m.string[: m.start(2) ], 'sf._domain_%s' % m.group(3), m.string[ m.end(2): ])
        
        
     #1 selection
     # 'maxmt': fields.related('no_spbu','maxmt', type='selection',  selection= _klmt_get,
    m = pat_selection.search(line)
    if m:
        return "%s%s%s" % (m.string[: m.start(2) ], 'sf._domain_%s' % m.group(3), m.string[ m.end(2): ])
        pat_selection
     #2 : DEF
    elif pat_def.search(line):
        return '#'+line
        
     #3 : RETURN
    elif pat_return.search(line):
        return '#'+line
    else:
        m = pat_from.search(line)
        if m:
            return "%s%s%s" % (m.string[: m.start(1) ], 'selection as sf', m.string[ m.end(1): ])
    
        return line
    
print '#'*40    

for mt in mts:
    # print '-', mt
    print '>', stringify(mt)
    # print
    

    
import sys

print 'Number of arguments:', len(sys.argv), 'arguments.'
print 'Argument List:', str(sys.argv)

if len(sys.argv) > 1:
    file_py = sys.argv[1]
    print 'py=', file_py
    
    res = []
#     line_has_data = False
#     line_has_fname = False
#     eol = None
    with open(file_py, "r") as f:
        for i, line in enumerate(f):
            line2 = stringify(line)
            print '.',
            # print line,
            # if line != line2: print '@',line2,
            res.append(line2) #copy line by line
            #get /n/r
#             if not eol:
#                 w = len( line.strip('\n\r') )
#                 eol = line[w:] # got only line delimiter, because we don't want to disturb the whole lines
                            
                            
    with open(file_py, "w") as fh:
        fh.write(''.join(res) )