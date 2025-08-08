from pymongo import MongoClient
client= MongoClient('mongodb://localhost:27017/')
Db= client['MRECWAI']
collection = Db['Students']
doc={'name': 'dd', 'class No': '209', 'branch': 'AI', 'year': '3rd year', 'courses' :['Python','C','java','ML/DL']}
collection.insert_one(doc)

collection2=Db['Marks']
markdoc={'name': 'cdd', 'class No': '209', 'branch': 'AI', 'year': '3rd year', 'courses' :['Python','C','java','ML/DL'],'marks' : 99}
collection2.insert_one(markdoc)

result = collection.find_one({'name': 'aa'})
print(result)

#markdoc=[
    #{'name': 'aa', 'class No': '209', 'branch': 'AI', 'year': '3rd year', 'courses' :['Python','C','java','ML/DL'],'marks' : 99}
   # {'name': 'bc', 'class No': '209', 'branch': 'AI', 'year': '3rd year', 'courses' :['Python','C','java','ML/DL'],'marks' : 98}
    #{'name': 'cd', 'class No': '209', 'branch': 'AI', 'year': '3rd year', 'courses' :['Python','C','java','ML/DL'],'marks' : 97}
    #{'name': 'ac', 'class No': '209', 'branch': 'AI', 'year': '3rd year', 'courses' :['Python','C','java','ML/DL'],'marks' : 99}]
#collection2.insert_many(markdoc)

resultall = collection.find()
#print(resultall)

for stu in resultall:
    print(stu)
#single codition to verify and update
updatereco= collection.update_one(
{'name': 'dd'},
{'$set': {'class No':'210'}}
)

#multiple condition to verify and update
updatereco= collection.update_one(
{'name': 'cc','year': '3rd year'},
{'$set': {'class No':'211'}}
)

#single codition to verify and delete
deleteeco= collection.delete_one(
{'name': 'dd'}
)
#multiple condition to verify and delete
deleteeco= collection.delete_many({'name': 'ee', 'branch': 'AI'})

#delete all records
deleteall= collection2.delete_many({})

#to find all student record
resultall = collection.find()
#print(resultall)
for stu in resultall:
    print(stu)