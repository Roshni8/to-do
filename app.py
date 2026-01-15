from flask import Flask, render_template , request , redirect ,url_for, flash
from tinydb import TinyDB, Query
import random

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Required for flash messages
#createing typedb
db = TinyDB('db.json')


@app.route("/")
def root():
    todo_list = db.all()
    # Sort todos: starred first, then by id
    todo_list = sorted(todo_list, key=lambda x: (not x.get('starred', False), x.get('id', 0)))
    return render_template('index.html',todo_list=todo_list)

@app.route("/add",methods=["POST"])
def add():
    #add new item
    title = request.form.get("title")
    db.insert({'id':random.randint(0, 1000),'title': title, 'complete': False, 'starred': False})
    return redirect(url_for("root"))

@app.route("/update",methods=["POST"])
def update():
    #update the todo titel
    todo_db = Query()
    newTest = request.form.get('inputField')
    todo_id =  request.form.get('hiddenField')
    db.update({"title": newTest},todo_db.id == int(todo_id))
    return redirect(url_for("root"))

@app.route("/delete/<int:todo_id>")
def delete(todo_id):
    #delete the todo 
    todo_db = Query()
    db.remove(todo_db.id == todo_id)
    return redirect(url_for("root"))

@app.route("/complete/<int:todo_id>")
def complete(todo_id):
    #mark complete
    todo_db = Query()
    db.update({"complete": True},todo_db.id == todo_id)
    return redirect(url_for("root"))

@app.route("/star/<int:todo_id>")
def star(todo_id):
    #toggle star status
    todo_db = Query()
    todo = db.search(todo_db.id == todo_id)
    if todo:
        current_starred = todo[0].get('starred', False)
        
        # If trying to star, check if there are already 3 starred items
        if not current_starred:
            starred_count = len([t for t in db.all() if t.get('starred', False)])
            if starred_count >= 3:
                flash("Unstar some to star a new item", "error")
                return redirect(url_for("root"))
        
        # Toggle star status
        db.update({"starred": not current_starred}, todo_db.id == todo_id)
    return redirect(url_for("root"))
    

if __name__ == '__main__':
    app.run(debug=True)