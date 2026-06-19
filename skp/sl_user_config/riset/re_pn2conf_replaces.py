import re
from re import search, match



mts = '''                    if produk_list_code==False:  produk_list_code=pn2_conf['PickLOAuto']['productlistdefault']
                solist=eval(pn2_conf['snd']['sales_org_list'])
        fingerip=str(pn2_conf[fingersection]['ipadd']) '''.split('\n')

Fdata = """(pn2_conf\[(['"]*\w+['"]*)\]\[(['"]*\w+['"]*)\])"""
#print ('pattern=', `Fdata`)
pattern_slc = re.compile(Fdata)   
for mt in mts:
    #print ('find on', `mt`)
    m = pattern_slc.search(mt)      # No match as "o" is not at the start of "dog".
    if m:
        #print ('\t group:', m.groups())
        #print ('\t found:', `m.string[ m.start() : m.end() ]`)
        #print ('\t got:', `m.group(1)`)
        #print ('\t get1:', `m.group(2)`)
        #print ('\t get3:', `m.group(3)`)
        print ('\tsearch success')
    else:    
        print ('\tsearch failed')        

def ucfy(line):
    m = pattern_slc.search(line)
    if m:
        toreplace = m.string[ m.start() : m.end() ]
        replacement = "user_config.get(cr, %s, %s)" % (m.group(2), m.group(3))
        return line.replace(toreplace, replacement)
    else:
        return line
    
for mt in mts:
    print ('-', mt)
    print ('>', ucfy(mt))
    print
    

    
import sys

print ('Number of arguments:', len(sys.argv), 'arguments.')
print ('Argument List:', str(sys.argv))

if len(sys.argv) > 1:
    file_py = sys.argv[1]
    print ('py=', file_py)
    
    res = []
#     line_has_data = False
#     line_has_fname = False
#     eol = None
    with open(file_py, "r") as f:
        for i, line in enumerate(f):
            line2 = ucfy(line)
            print ('.',)
            # print line,
            # if line != line2: print '@',line2,
            res.append(line2) #copy line by line
            #get /n/r
#             if not eol:
#                 w = len( line.strip('\n\r') )
#                 eol = line[w:] # got only line delimiter, because we don't want to disturb the whole lines
                            
                            
    with open(file_py, "w") as fh:
        fh.write(''.join(res) )