from flask import Flask,render_template,request,redirect,session
import sqlite3

app=Flask(__name__)
app.secret_key="quiz"

def init_db():
    conn=sqlite3.connect('database.db')
    c=conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS questions(id INTEGER PRIMARY KEY AUTOINCREMENT,question TEXT,option1 TEXT,option2 TEXT,option3 TEXT,option4 TEXT,answer TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS leaderboard(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT,score INTEGER)")
    conn.commit()
    conn.close()

def insert_sample():
    conn=sqlite3.connect('database.db')
    c=conn.cursor()
    c.execute("DELETE FROM questions")
    questions=[
        ("What was the language Python named after?","Monty Python","Python snake","Greek mythology","A programming concept","Monty Python"),
        ("What is the output of \"hi\" ** 2?","TypeError","hihi","hi2","SyntaxError","TypeError"),
        ("Which of these is a mutable ordered datatype?","List","Tuple","Both","None","List"),
        ("What is the output of \"hi\"*2?","hihi","TypeError","hi2","SyntaxError","hihi"),
        ("What is the result of x = 5, y = 10, x = y, print(x)?","5","10","x","Error","10"),
        ("Which of these is the correct way to create a list in Python?","(1,2,3)","{1,2,3}","[1,2,3]","<1,2,3>","[1,2,3]"),
        ("What does the '%' operator do?","Calculates percentage","Returns quotient","Returns remainder","Multiplies numbers","Returns remainder"),
        ("How do you start a single-line comment in Python?","//","/* */","#","--","#"),
        ("If colors = ['red','blue','green'], what is colors[0]?","red","blue","1","Error","red"),
        ("How do you find length of string s?","s.count()","length(s)","len(s)","s.size()","len(s)")
    ]
    c.executemany("INSERT INTO questions(question,option1,option2,option3,option4,answer) VALUES(?,?,?,?,?,?)",questions)
    conn.commit()
    conn.close()

@app.route('/',methods=['GET','POST'])
def home():
    if request.method=='POST':
        session['name']=request.form['name']
        return redirect('/quiz')
    return render_template('home.html')

@app.route('/quiz',methods=['GET','POST'])
def quiz():
    if 'name' not in session:
        return redirect('/')

    conn=sqlite3.connect('database.db')
    c=conn.cursor()
    c.execute("SELECT * FROM questions")
    questions=c.fetchall()
    conn.close()

    if 'qno' not in session:
        session['qno']=0
        session['score']=0

    if request.method=='POST':
        selected=request.form.get('answer')
        correct=questions[session['qno']][6]
        
        if selected and selected.strip().lower()==correct.strip().lower():
            session['score']+=1

        session['qno']+=1

    if session['qno']>=len(questions):
        score=session['score']
        name=session.get('name','Guest')

        conn=sqlite3.connect('database.db')
        c=conn.cursor()
        c.execute("INSERT INTO leaderboard(name,score) VALUES(?,?)",(name,score))
        conn.commit()

        c.execute("SELECT * FROM leaderboard ORDER BY score DESC")
        data=c.fetchall()
        conn.close()

        session.pop('qno')
        session.pop('score')

        return render_template('result.html',score=score,leaderboard=data)

    return render_template('quiz.html',question=questions[session['qno']])

if __name__=='__main__':
    init_db()
    insert_sample()
    app.run(debug=True)