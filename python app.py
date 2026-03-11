from flask import Flask,request,jsonify,session,redirect,render_template_string
import random
import time

app=Flask(__name__)
app.secret_key="ultratool"

# =================
# DATABASE
# =================

db={
"adminKey":"t123",
"keys":{
"1":{"time":"unlimited"}
}
}

history=[]

# =================
# ANALYZER LOGIC
# =================

def analyze(seq):

    taiScore=0
    xiuScore=0
    pattern="GF"

    last2="".join(seq[-2:])
    last3="".join(seq[-3:])
    last4="".join(seq[-4:])

    t=seq.count("T")
    x=seq.count("X")

    if last3=="TTT":
        taiScore+=60
        pattern="Cầu bệt Tài"

    if last3=="XXX":
        xiuScore+=60
        pattern="Cầu bệt Xỉu"

    if last2=="TX":
        taiScore+=40
        pattern="Cầu 1-1"

    if last2=="XT":
        xiuScore+=40
        pattern="Cầu 1-1"

    if last4=="TTXX":
        taiScore+=30
        pattern="Cầu 2-2"

    if last4=="XXTT":
        xiuScore+=30
        pattern="Cầu 2-2"

    if t>x:
        xiuScore+=20

    if x>t:
        taiScore+=20

    total=taiScore+xiuScore

    if total==0:
        return {"error":"Thiếu dữ liệu"}

    if taiScore>xiuScore:
        result="T"
        percent=round(taiScore/total*100)
    else:
        result="X"
        percent=round(xiuScore/total*100)

    confidence="thấp"

    if percent>=85:
        confidence="cao"
    elif percent>=65:
        confidence="trung bình"

    return {
    "result":result,
    "percent":percent,
    "confidence":confidence,
    "pattern":pattern
    }

# =================
# LOGIN PAGE
# =================

@app.route("/",methods=["GET","POST"])
def login():

    if request.method=="POST":

        key=request.form.get("key")

        time.sleep(1)

        if key in db["keys"]:
            session["user"]=True
            return redirect("/tool")

        if key==db["adminKey"]:
            session["admin"]=True
            return redirect("/admin")

    return """
<body style='background:black;color:#00ff9c;font-family:monospace;text-align:center;margin-top:100px;'>

<h1>TAIXIU ANALYZER</h1>

<form method="post">

<input name="key" placeholder="Nhập key" style="padding:10px">

<br><br>

<button style="padding:10px 30px">LOGIN</button>

</form>

<p>ADMIN KEY để vào panel admin</p>

</body>
"""

# =================
# TOOL PAGE
# =================

@app.route("/tool")
def tool():

    if not session.get("user"):
        return redirect("/")

    return """

<!DOCTYPE html>
<html>

<head>

<style>

body{
background:black;
color:#00ff9c;
font-family:monospace;
text-align:center;
margin-top:40px;
}

.title{
font-size:32px;
text-shadow:0 0 10px #00ff9c;
}

.owner{
margin-bottom:30px;
color:#00ffaa;
}

button{
padding:15px 30px;
margin:10px;
font-size:20px;
border:none;
cursor:pointer;
border-radius:6px;
}

.tai{
background:#00ff9c;
color:black;
}

.xiu{
background:red;
color:white;
}

#result{
margin-top:30px;
font-size:22px;
}

</style>

</head>

<body>

<div class="title">TAIXIU ANALYZER</div>
<div class="owner">TOOL ĐỘC QUYỀN – NGUYỄN HOÀNG ANH</div>

<button class="tai" onclick="add('T')">TÀI</button>
<button class="xiu" onclick="add('X')">XỈU</button>

<div id="result"></div>

<script>

let seq=[]

function add(v){

if(seq.length>=20) seq.shift()

seq.push(v)

analyze()

}

async function analyze(){

let r=await fetch("/api/analyze",{

method:"POST",

headers:{"Content-Type":"application/json"},

body:JSON.stringify({sequence:seq})

})

let d=await r.json()

if(d.error){

result.innerText=d.error
return

}

let text=">>> Dự đoán: "

text+=d.result==="T"?"TÀI":"XỈU"

text+=" | "+d.percent+"%"

text+=" | "+d.confidence

text+=" | "+d.pattern

document.getElementById("result").innerText=text

}

</script>

<br><br>

<a href="/history">XEM HISTORY</a>

<br><br>

<a href="/logout">LOGOUT</a>

</body>

</html>

"""

# =================
# API ANALYZE
# =================

@app.route("/api/analyze",methods=["POST"])
def api_analyze():

    data=request.json.get("sequence")

    if not data or len(data)<5:
        return jsonify({"error":"Thiếu dữ liệu"})

    result=analyze(data)

    history.append({
    "sequence":data,
    "result":result
    })

    return jsonify(result)

# =================
# HISTORY
# =================

@app.route("/history")
def history_api():

    if not session.get("user"):
        return redirect("/")

    return jsonify(history)

# =================
# ADMIN PANEL
# =================

@app.route("/admin",methods=["GET","POST"])
def admin():

    if not session.get("admin"):
        return redirect("/")

    if request.method=="POST":

        action=request.form.get("action")

        if action=="add":

            new_key="vip"+str(random.randint(1000,9999))
            db["keys"][new_key]={"time":"unlimited"}

        if action=="delete":

            k=request.form.get("key")
            db["keys"].pop(k,None)

    keys=list(db["keys"].keys())

    html="<h2>ADMIN PANEL</h2>"

    html+="<form method='post'>"

    html+="<button name='action' value='add'>ADD KEY</button>"

    html+="</form>"

    html+="<h3>KEY LIST</h3>"

    for k in keys:

        html+=f"""
        <form method='post'>
        {k}
        <input type='hidden' name='key' value='{k}'>
        <button name='action' value='delete'>DELETE</button>
        </form>
        """

    html+="<br><a href='/'>LOGOUT</a>"

    return html

# =================
# LOGOUT
# =================

@app.route("/logout")
def logout():

    session.clear()
    return redirect("/")

# =================
# SERVER
# =================

if __name__=="__main__":
    app.run(host="0.0.0.0",port=5000)
