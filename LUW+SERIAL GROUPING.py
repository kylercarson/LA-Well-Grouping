# -*- coding: utf-8 -*-
"""
Created on Thu Jun 28 09:18:45 2022

@author: Kyler Carson

CREATED BY KYLER CARSON
FOR RUSSEL K HALL AND ASSOCIATES
"""
#this program will group well serial numbers together that have correlating luw numbers
from operator import itemgetter
import csv
import os
import PySimpleGUI as sg
from collections import defaultdict
from collections import defaultdict, namedtuple
import itertools as it
import collections
from networkx.utils.union_find import UnionFind
from alive_progress import alive_it
import time
import alive_progress

#this inout is for the file that contains well's serial number and luw code
#MAKE SURE THE FILE NAME ONLY HAS ONE PERIOD IN IT, OR IT WILL NOT CREATE A NEW FILE CORRECTLY
luw_for_grouping = sg.popup_get_file('What file would you like to be grouped?')
path = luw_for_grouping
data = []
#read file
with open(path) as f:
        c = csv.reader(f)
        for row in c:
            data.append(row)
         
#create list with needed serial OR LUW codes, this program takes luw codes
#this input is for the serial numbers of the wells you want included in the report
associated_serial = sg.popup_get_file('What file has the serial numbers you would like to use?')
luwdata = []
with open(associated_serial) as f:
        c = csv.reader(f)
        for row in c:
            luwdata.append(row)

#convert needed luw to integer
newdata = []
for n in range(len(luwdata)):
    try:
        newlist = []
        luw = luwdata[n][0]
        newlist.append(int(luw))
        newdata.append(newlist)
    except ValueError or IndexError:
        continue
luwdata = newdata   

#convert luw and serial to integer
newdata = []
for n in range(len(data)):
    if n == 0:
        continue
    try:
        newlist = []
        luw = data[n][0]
        serial = data[n][1]
        scode = data[n][2]
        scoded = data[n][3]
        newlist.append(int(luw))
        newlist.append(int(serial))
        newlist.append(int(scode))
        newlist.append((scoded))
        newdata.append(newlist)
    except ValueError:
        continue
data = newdata 

#creating dictionary
wells = defaultdict(list)
#soring based on matching luw
for luw, *record in data:
    well = (record[0])
    wells[luw].append((well))

#this will group together any dictionary values with matches
# construct union-find data structure
c = UnionFind()
for lst in alive_it(wells.values()):
    c.union(*lst)

# get the disjoint sets as sorted lists
result = list(map(sorted, c.to_sets()))
result

#get luw in groups from matching serial
luw_grouped = []
for i in alive_it(range(len(result))):
    temp = []
    for n in (range(len(result[i]))):
        for k in (range(len(data))):
            if result[i][n] == data[k][1]:
                temp.append(data[k][0])
    luw_grouped.append(temp)        
        
#remove duplicates
no_dup = []
for i in alive_it(range(len(luw_grouped))):
    temp = []
    for n in luw_grouped[i]:
        if n not in temp:
            temp.append(n)
    no_dup.append(temp)
luw_grouped = no_dup
        
luw_grouped.sort(key = len , reverse = True)

#search dictionary using list of luw codes and return the serial associated with the luw
final_dict = {}
luw_list = []
serial_list = []
for i in alive_it(range(len(luw_grouped))):
    luwtemp = []
    serialtemp = []
    for n in range(len(luw_grouped[i])):
        if luw_grouped[i][n] in wells.keys():
            luwtemp.append(luw_grouped[i][n])
            serialtemp.append(wells.get(luw_grouped[i][n]))
    luwtemp = tuple(luwtemp)
    final_dict[luwtemp] = serialtemp
fpoop = final_dict


#remove luw that arent in petra
grouped = {}
luwdata = [x for xs in luwdata for x in xs]
x = tuple(final_dict.keys())
for i in alive_it(range(len(x))):
    counter = 0
    xval = list(map(int, x[i]))
    for n in range(len(xval)):
        if xval[n] in luwdata:
            counter += 1
    if counter != 0:
        grouped[x[i]] = final_dict[x[i]]

final_dict = grouped
# open CSV file and assign header and write data
for i in range(len(str(luw_for_grouping))):
    if str(luw_for_grouping)[i] == ".":
        count = i
        break
newfile = luw_for_grouping[:count] + "_grouped3.csv"
with open(newfile, 'w' , newline = '') as file:
    writer = csv.writer(file)
    for key, value in final_dict.items():
        writer.writerow(key)
        writer.writerow(value)
        writer.writerow("")
