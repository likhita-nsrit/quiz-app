from flask import Flask,render_template,request,redirect,session
import sqlite3,random

app=Flask(__name__)
app.secret_key="quiz"

def init_db():
    conn=sqlite3.connect('database.db')
    c=conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS questions(id INTEGER PRIMARY KEY AUTOINCREMENT,question TEXT,option1 TEXT,option2 TEXT,option3 TEXT,option4 TEXT,answer TEXT,topic TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS leaderboard(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT,score INTEGER,topic TEXT)")
    conn.commit()
    conn.close()

def insert_sample():
    conn=sqlite3.connect('database.db')
    c=conn.cursor()
    c.execute("DELETE FROM questions")

    questions=[
        # Python
        ("What was the language Python named after?","Monty Python","Python snake","Greek mythology","A programming concept","Monty Python","Python"),
        ("What is the output of \"hi\"**2?","TypeError","hihi","hi2","SyntaxError","TypeError","Python"),
        ("Which is mutable?","List","Tuple","Both","None","List","Python"),
        ("What is the output of \"hi\"*2?","hihi","TypeError","hi2","SyntaxError","hihi","Python"),
        ("x=5,y=10,x=y print(x)?","5","10","x","Error","10","Python"),
        ("Syntax for list?","(1,2,3)","{1,2,3}","[1,2,3]","<1,2,3>","[1,2,3]","Python"),
        ("% operator is used for...?","Percentage","Quotient","Remainder","Multiply","Remainder","Python"),
        ("Symbol for single line comment?","//","/* */","#","--","#","Python"),
        ("Which part of dictionary is mutable?","key","value","both","none","value","Python"),
        ("How to get the Length of s?","count()","length()","len()","size()","len()","Python"),

        # HTML
        ("HTML stands for?","Hyper Trainer","Hyper Text Markup Language","Hyper Text Marketing","None","Hyper Text Markup Language","HTML"),
        ("Tag for link?","<a>","<link>","<href>","<url>","<a>","HTML"),
        ("Which of these is the Image tag?","<img>","<pic>","<image>","<src>","<img>","HTML"),
        ("Paragraph tag?","<p>","<para>","<text>","<pg>","<p>","HTML"),
        ("Heading tag?","<h1>","<head>","<heading>","<title>","<h1>","HTML"),
        ("What is the tag for line breaking?","<br>","<lb>","<break>","<b>","<br>","HTML"),
        ("Which tag is used for unordered list?","<ul>","<li>","<list>","<ol>","<ul>","HTML"),
        ("How do you make your text bold?","<b>","<bold>","<strong>","<br>","<b>","HTML"),
        ("What is the Title tag?","<title>","<head>","<meta>","<h1>","<title>","HTML"),
        ("How to create a form?","<form>","<input>","<label>","<submit>","<form>","HTML"),

        # CSS
        ("CSS stands for?","Color Style Sheet","Cascading Style Sheet","Creative Style","None","Cascading Style Sheet","CSS"),
        ("Property for color?","font","color","text","bg","color","CSS"),
        ("Background color?","bgcolor","background-color","color","back","background-color","CSS"),
        ("Center text?","text-align","align","center","text","text-align","CSS"),
        ("Font size?","font-size","size","text-size","font","font-size","CSS"),
        ("ID selector?","#id",".id","*id","id"," #id","CSS"),
        ("Class selector?",".class","#class","*class","class",".class","CSS"),
        ("Margin property?","margin","space","gap","padding","margin","CSS"),
        ("Padding property?","padding","margin","gap","space","padding","CSS"),
        ("Border property?","border","line","outline","edge","border","CSS"),

        # Flask
        ("Flask is?","Framework","Language","DB","Tool","Framework","Flask"),
        ("Route decorator?","@app.route","@route","@flask","@app","@app.route","Flask"),
        ("Template function?","render","render_template","template","show","render_template","Flask"),
        ("Request method?","GET","POST","Both","None","Both","Flask"),
        ("Session used for?","Store data","Delete data","Run code","None","Store data","Flask"),
        ("Database used?","SQLite","MySQL","MongoDB","All","SQLite","Flask"),
        ("Redirect function?","go","redirect","move","route","redirect","Flask"),
        ("Flask uses?","Python","Java","C++","JS","Python","Flask"),
        ("HTML stored in?","templates","static","files","pages","templates","Flask"),
        ("CSS stored in?","static","templates","css","files","static","Flask")
    ]

    c.executemany("INSERT INTO questions(question,option1,option2,option3,option4,answer,topic) VALUES(?,?,?,?,?,?,?)",questions)
    conn.commit()
    conn.close()

@app.route('/',methods=['GET','POST'])
def home():
    if request.method=='POST':
        session['name']=request.form['name']
        session['topic']=request.form['topic']
        return redirect('/quiz')
    return render_template('home.html')

@app.route('/quiz',methods=['GET','POST'])
def quiz():
    if 'name' not in session:
        return redirect('/')

    conn=sqlite3.connect('database.db')
    c=conn.cursor()
    c.execute("SELECT * FROM questions WHERE topic=?", (session['topic'],))
    questions=c.fetchall()
    conn.close()

    if 'qno' not in session:
        session['qno']=0
        session['score']=0
        random.shuffle(questions)
        session['questions']=questions[:10]

    questions=session['questions']

    if request.method=='POST':
        selected=request.form.get('answer')
        correct=questions[session['qno']][6]

        if selected and selected.strip().lower()==correct.strip().lower():
            session['score']+=1

        session['qno']+=1

    if session['qno']>=len(questions):
        score=session['score']
        name=session.get('name','Guest')
        topic=session.get('topic')

        conn=sqlite3.connect('database.db')
        c=conn.cursor()
        c.execute("INSERT INTO leaderboard(name,score,topic) VALUES(?,?,?)",(name,score,topic))
        conn.commit()

        session.clear()

        return render_template('result.html',score=score,topic=topic)

    return render_template('quiz.html',question=questions[session['qno']])

@app.route('/leaderboard/<topic>')
def leaderboard(topic):
    conn=sqlite3.connect('database.db')
    c=conn.cursor()

    c.execute("SELECT name,score FROM leaderboard WHERE topic=? ORDER BY score DESC",(topic,))
    data=c.fetchall()

    conn.close()

    return render_template('leaderboard.html',data=data,topic=topic)

if __name__=='__main__':
    init_db()
    insert_sample()
    app.run(debug=True)