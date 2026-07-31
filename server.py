#!/usr/bin/env python3
"""
校园互助平台 v2 — SQLite 版，零配置直接启动
启动: python3 server.py
访问: http://localhost:9000
"""
import http.server, json, os, urllib.parse, hashlib, time, sqlite3, socketserver, random

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campus.db')

def init_db():
    db = sqlite3.connect(DB_FILE)
    db.row_factory = sqlite3.Row
    db.executescript('''
        CREATE TABLE IF NOT EXISTS t_user(
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            student_id TEXT DEFAULT '',
            password TEXT NOT NULL,
            nickname TEXT NOT NULL,
            avatar TEXT DEFAULT '😊',
            phone TEXT,
            dormitory TEXT,
            bg TEXT DEFAULT '',
            gender TEXT DEFAULT '',
            school TEXT,
            points INTEGER DEFAULT 80,
            cancel_count INTEGER DEFAULT 0,
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS t_task(
            task_id INTEGER PRIMARY KEY AUTOINCREMENT,
            publisher_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            reward TEXT,
            location TEXT,
            deadline TEXT,
            status TEXT DEFAULT 'open',
            helper_id INTEGER,
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
            accept_time DATETIME,
            done_time DATETIME
        );
        CREATE TABLE IF NOT EXISTS t_message(
            msg_id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id INTEGER NOT NULL,
            sender_id INTEGER NOT NULL,
            receiver_id INTEGER NOT NULL,
            content TEXT NOT NULL,
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
            is_read INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS t_forum(
            post_id INTEGER PRIMARY KEY AUTOINCREMENT,
            author_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS t_forum_reply(
            reply_id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL,
            parent_id INTEGER DEFAULT NULL,
            author_id INTEGER NOT NULL,
            content TEXT NOT NULL,
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS t_complaint(
            complaint_id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id INTEGER NOT NULL,
            complainant_id INTEGER NOT NULL,
            target_id INTEGER NOT NULL,
            reason TEXT NOT NULL,
            detail TEXT,
            status TEXT DEFAULT 'pending',
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS t_rating(
            rating_id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id INTEGER NOT NULL,
            rater_id INTEGER NOT NULL,
            rated_id INTEGER NOT NULL,
            score INTEGER NOT NULL,
            comment TEXT,
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(task_id, rater_id)
        );
    ''')
    # 检查是否有测试数据
    r = db.execute("SELECT COUNT(*) FROM t_user").fetchone()[0]
    if r == 0:
        db.executescript('''
            INSERT INTO t_user(username,student_id,password,nickname,avatar,phone,dormitory,school,points,gender) VALUES
            ('2756293642','2756293642','8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92','烂挑花','👨‍💻','','','重庆邮电大学',100,'男'),
            ('chenzh','','8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92','陈梓恒','🙋‍♂️','','','重庆邮电大学',80,'男'),
            ('linzy','','8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92','林泽宇','🙋‍♂️','','','重庆邮电大学',80,'男'),
            ('zhoujy','','8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92','周俊屹','🙋‍♂️','','','重庆邮电大学',80,'男'),
            ('wujr','','8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92','吴嘉睿','🙋‍♂️','','','重庆邮电大学',80,'男'),
            ('zhengshy','','8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92','郑书扬','🙋‍♂️','','','重庆邮电大学',80,'男'),
            ('huangjl','','8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92','黄景霖','🙋‍♂️','','','重庆邮电大学',80,'男'),
            ('xubc','','8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92','徐柏川','🙋‍♂️','','','重庆邮电大学',80,'男'),
            ('mayf','','8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92','马翊凡','🙋‍♂️','','','重庆邮电大学',80,'男'),
            ('fangsq','','8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92','方绍谦','🙋‍♂️','','','重庆邮电大学',80,'男'),
            ('qinyh','','8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92','秦昱航','🙋‍♂️','','','重庆邮电大学',80,'男'),
            ('liry','','8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92','李若瑶','🙋‍♀️','','','重庆邮电大学',80,'女'),
            ('zhangyt','','8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92','张语桐','🙋‍♀️','','','重庆邮电大学',80,'女'),
            ('wangxr','','8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92','王欣冉','🙋‍♀️','','','重庆邮电大学',80,'女'),
            ('liusy','','8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92','刘思妤','🙋‍♀️','','','重庆邮电大学',80,'女'),
            ('yangxn','','8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92','杨汐诺','🙋‍♀️','','','重庆邮电大学',80,'女'),
            ('hezx','','8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92','何知夏','🙋‍♀️','','','重庆邮电大学',80,'女'),
            ('luosh','','8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92','罗舒卉','🙋‍♀️','','','重庆邮电大学',80,'女'),
            ('zhongwn','','8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92','钟婉宁','🙋‍♀️','','','重庆邮电大学',80,'女'),
            ('sumy','','8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92','苏沐瑶','🙋‍♀️','','','重庆邮电大学',80,'女'),
            ('daiyc','','8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92','戴雨澄','🙋‍♀️','','','重庆邮电大学',80,'女');
        ''')
        # 为每个学校生成一条演示任务
        db.executescript('''
            INSERT INTO t_forum(author_id,title,content) VALUES
            (2,'【公告】校园互助平台使用指南','欢迎大家使用校园互助平台！发布任务时请写清楚需求和报酬，接单后记得及时沟通哦~'),
            (12,'请问图书馆打印怎么收费？','最近去图书馆打印论文，有同学知道黑白和彩印的价格吗？'),
            (7,'推荐一个好用的校园地图小程序','发现一个小程序可以查看学校所有建筑的位置，新生必备！');
        ''')
        # 20个新同学每人一条任务
        new_tasks = [
            (2,'陈梓恒','帮忙取快递','快递','菜鸟驿站取个快递送到明理苑5舍','5.00元','菜鸟驿站'),
            (3,'林泽宇','代购奶茶','代购','校门口奶茶店买两杯珍珠奶茶送到宁静苑','8.00元','校门口'),
            (4,'周俊屹','拼车去高铁站','拼车','周五下午拼车去重庆北站','15.00元','校门口'),
            (5,'吴嘉睿','借充电宝','借物','图书馆自习忘带充电宝了','2.00元','图书馆'),
            (6,'郑书扬','问高数题','学习','求大佬帮忙讲解一下高数下册三重积分','8.00元','教学楼'),
            (7,'黄景霖','帮忙带饭','带饭','食堂带一份黄焖鸡米饭到知行苑','5.00元','食堂'),
            (8,'徐柏川','电脑清灰','维修','笔记本风扇有点响，求帮忙清个灰','15.00元','兴业苑1舍'),
            (9,'马翊凡','打印论文','打印','毕业论文30页双面打印装订','10.00元','图书馆'),
            (10,'方绍谦','代购药','代购','校医院帮忙买一盒感冒灵','5.00元','校医院'),
            (11,'秦昱航','一起打球','运动','周末下午约篮球 4缺1','0.00元','篮球场'),
            (12,'李若瑶','代取快递','快递','菜鸟驿站4号柜取两个快递送到宁静苑','5.00元','菜鸟驿站'),
            (13,'张语桐','打印资料','打印','5页彩色简历打印','5.00元','图书馆'),
            (14,'王欣冉','借计算器','借物','明天考试忘带计算器了求借','3.00元','教学楼'),
            (15,'刘思妤','问英语题','学习','求帮忙改一下英语作文语法','6.00元','图书馆'),
            (16,'杨汐诺','帮忙带饭','带饭','食堂带一份麻辣烫到宁静苑','5.00元','食堂'),
            (17,'何知夏','拼车去商场','拼车','周末拼车去观音桥逛街','10.00元','校门口'),
            (18,'罗舒卉','借正装','借物','下周答辩需要借一身正装','10.00元','明理苑3舍'),
            (19,'钟婉宁','代购水果','代购','校门口水果店买一盒草莓','8.00元','校门口'),
            (20,'苏沐瑶','帮忙占座','其他','图书馆帮忙占个考研座位','5.00元','图书馆'),
            (21,'戴雨澄','借相机','借物','周末出去玩想借个微单用一天','10.00元','明志苑2舍'),
        ]
        for uid,name,title,cat,desc,reward,loc in new_tasks:
            db.execute("INSERT INTO t_task(publisher_id,title,category,description,reward,location,status,helper_id) VALUES(?,?,?,?,?,?,'open',NULL)",
                       (uid, title, cat, desc, reward, loc))
    db.commit()
    return db

def get_db():
    db = sqlite3.connect(DB_FILE, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("PRAGMA busy_timeout=5000")
    db.execute("PRAGMA synchronous=NORMAL")
    db.execute("PRAGMA cache_size=-8000")
    return db

SESSION = {}
init_db()
print('  数据库已就绪')

def sha256(s):
    return hashlib.sha256(s.encode()).hexdigest()

def api_json(ok, data=None, msg=''):
    return json.dumps({'ok':ok, 'data':data, 'msg':msg}, ensure_ascii=False)

def get_user(token):
    uid = SESSION.get(token)
    if not uid: return None
    db = get_db()
    u = db.execute("SELECT user_id,username,nickname,avatar,bg,school,phone,dormitory,gender,points,cancel_count FROM t_user WHERE user_id=?", (uid,)).fetchone()
    db.close()
    return dict(u) if u else None

class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        p = self.path.split('?')[0]
        if p == '/ping': self._reply(200, '{"ok":true}')
        elif p == '/': self._html()
        elif p == '/api/myinfo': self._myinfo()
        elif p == '/api/tasks': self._tasks()
        elif p.startswith('/api/task/'):
            self._task_detail(p.split('/')[-1])
        elif p == '/api/messages': self._msgs()
        elif p == '/api/msg/inbox': self._msg_inbox()
        elif p == '/api/msg/chat': self._msg_chat()
        elif p.startswith('/api/msg/delete'): self._msg_delete()
        elif p.startswith('/api/user/'):
            self._user_info(p.split('/')[-1])
        elif p == '/api/notify': self._notify()
        elif p == '/api/complaints': self._complaints()
        elif p == '/api/forum': self._forum_posts()
        elif p.startswith('/api/forum/'):
            self._forum_detail(p.split('/')[-1])
        else: self._reply(404, '{}')

    def do_POST(self):
        body = {}
        if self.headers.get('Content-Length'):
            body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        p = self.path.split('?')[0]
        routes = {
            '/api/register':    lambda b: self._register(b),
            '/api/login':       lambda b: self._login(b),
            '/api/task/create': lambda b: self._task_create(b),
            '/api/task/accept': lambda b: self._task_accept(b),
            '/api/task/done':   lambda b: self._task_done(b),
            '/api/task/cancel': lambda b: self._task_cancel(b),
            '/api/task/delete': lambda b: self._task_delete(b),
            '/api/message/send': lambda b: self._msg_send(b),
            '/api/rating/add':  lambda b: self._rating(b),
            '/api/forum/create': lambda b: self._forum_create(b),
            '/api/forum/reply':  lambda b: self._forum_reply(b),
            '/api/forum/delete': lambda b: self._forum_delete(b),
            '/api/complaint/add': lambda b: self._complaint_add(b),
            '/api/profile/save': lambda b: self._profile_save(b),
        }
        if p in routes: routes[p](body)
        else: self._reply(404, '{}')

    _html_bytes = None
    def _html(self):
        if Handler._html_bytes is None:
            with open(os.path.join(os.path.dirname(__file__), 'index.html'), 'rb') as f:
                Handler._html_bytes = f.read()
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(Handler._html_bytes)
    


    def _reply(self, code, body, mime='application/json'):
        self.send_response(code)
        self.send_header('Content-Type', mime+'; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Cache-Control', 'no-cache')
        self.end_headers()
        if isinstance(body, str): body = body.encode()
        self.wfile.write(body)

    def _token(self):
        return self.headers.get('Authorization', '').replace('Bearer ', '')

    def _register(self, b):
        u, sid, p, s = b.get('username','').strip(), b.get('student_id','').strip(), b.get('password','').strip(), b.get('school','').strip()
        if not s: return self._reply(200, api_json(False, msg='请选择学校'))
        if not u: return self._reply(200, api_json(False, msg='请输入用户名'))
        if len(p) < 4: return self._reply(200, api_json(False, msg='密码至少4位'))
        if len(u) < 2: return self._reply(200, api_json(False, msg='用户名至少2位'))
        try:
            db = get_db()
            db.execute("INSERT INTO t_user(username,student_id,password,nickname,school,points,gender) VALUES(?,?,?,?,?,80,'')", (u, sid, sha256(p), u, s))
            db.commit()
            new_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
            # 为新用户随机生成20个同学和任务
            surnames_m = ['陈','林','周','吴','郑','黄','徐','马','方','秦','张','王','李','刘','杨','何','罗','钟','苏','戴','赵','孙','胡','朱','高','郭','唐','沈','韩','冯']
            surnames_f = ['李','张','王','刘','杨','何','罗','钟','苏','戴','陈','林','周','赵','孙','胡','朱','高','郭','唐','沈','韩','冯']
            names_m = ['梓恒','泽宇','俊屹','嘉睿','书扬','景霖','柏川','翊凡','绍谦','昱航','子涵','浩然','宇轩','一鸣','天佑','文博','思远','志豪','明哲','俊杰']
            names_f = ['若瑶','语桐','欣冉','思妤','汐诺','知夏','舒卉','婉宁','沐瑶','雨澄','雨桐','晓萌','佳怡','思涵','紫萱','诗涵','梦洁','美琳','雪婷','静怡']
            categories = ['快递','打印','代购','带饭','问询','维修','拼车','借物','学习','运动','其他']
            titles_m = ['帮忙取快递','代购奶茶','拼车去高铁站','借充电宝','问高数题','帮忙带饭','电脑清灰','打印论文','代购药','一起打球']
            titles_f = ['代取快递','打印资料','借计算器','问英语题','帮忙带饭','拼车去商场','借正装','代购水果','帮忙占座','借相机']
            locations = ['明理苑1舍','明理苑3舍','宁静苑2舍','宁静苑5舍','知行苑4舍','兴业苑1舍','明志苑2舍','图书馆','食堂','教学楼','菜鸟驿站','校门口']
            rewards = ['3.00元','5.00元','8.00元','10.00元','15.00元']
            for i in range(20):
                is_male = i < 10
                surname = random.choice(surnames_m if is_male else surnames_f)
                name = random.choice(names_m if is_male else names_f)
                avatar = '🙋‍♂️' if is_male else '🙋‍♀️'
                uname = 'auto_'+str(new_id)+'_'+str(i)
                db.execute("INSERT INTO t_user(username,password,nickname,avatar,school,points,gender) VALUES(?,?,?,?,?,80,?)",
                           (uname, sha256('123456'), surname+name, avatar, s, '男' if is_male else '女'))
                pid = db.execute("SELECT last_insert_rowid()").fetchone()[0]
                title = random.choice(titles_m if is_male else titles_f)
                cat = random.choice(categories)
                reward = random.choice(rewards)
                loc = random.choice(locations)
                db.execute("INSERT INTO t_task(publisher_id,title,category,description,reward,location,status,helper_id) VALUES(?,?,?,?,?,?,'open',NULL)",
                           (pid, title, cat, surname+name+'发布的任务', reward, loc))
            db.commit(); db.close()
            self._reply(200, api_json(True, msg='注册成功！请登录'))
        except sqlite3.IntegrityError:
            self._reply(200, api_json(False, msg='该用户名已被注册'))
        except Exception as e:
            self._reply(200, api_json(False, msg='注册失败：'+str(e)))

    def _login(self, b):
        u, p = b.get('username','').strip(), b.get('password','').strip()
        db = get_db()
        user = db.execute("SELECT user_id,username,nickname,avatar,school,points FROM t_user WHERE username=? AND password=?", (u, sha256(p))).fetchone()
        db.close()
        if user:
            user = dict(user)
            token = sha256(u + str(time.time()))
            SESSION[token] = user['user_id']
            user.pop('password', None)
            self._reply(200, api_json(True, {'token': token, 'user': user}, '登录成功'))
        else:
            self._reply(200, api_json(False, msg='用户名或密码错误'))

    def _myinfo(self):
        u = get_user(self._token())
        if not u: return self._reply(401, api_json(False, msg='请先登录'))
        self._reply(200, api_json(True, u))

    def _tasks(self):
        p = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        cat = p.get('category',[''])[0]
        status = p.get('status',['open'])[0]
        is_my = p.get('my',['0'])[0] == '1'
        
        cur = get_user(self._token())
        if not cur: return self._reply(401, api_json(False, msg='请先登录'))
        
        db = get_db()
        sql = """SELECT t.*, u.nickname pub_name, u.avatar pub_avatar, h.nickname help_name, h.avatar help_avatar
                 FROM t_task t LEFT JOIN t_user u ON t.publisher_id=u.user_id LEFT JOIN t_user h ON t.helper_id=h.user_id
                 WHERE 1=1"""
        args = []
        
        # 只看同校
        if cur.get('school'):
            sql += " AND u.school=?"
            args.append(cur['school'])
        
        # 分类
        if cat:
            sql += " AND t.category=?"
            args.append(cat)
        
        # 我的任务（不分状态）
        if is_my:
            sql += " AND (t.publisher_id=? OR t.helper_id=?)"
            args.extend([cur['user_id'], cur['user_id']])
        else:
            # 按状态筛选（空=全部）
            if status and status != 'all':
                sql += " AND t.status=?"
                args.append(status)
        
        sql += " ORDER BY t.create_time DESC LIMIT 50"
        tasks = [dict(r) for r in db.execute(sql, args).fetchall()]
        db.close()
        self._reply(200, api_json(True, tasks))

    def _task_create(self, b):
        u = get_user(self._token())
        if not u: return self._reply(401, api_json(False, msg='请先登录'))
        db = get_db()
        db.execute("INSERT INTO t_task(publisher_id,title,category,description,reward,location,deadline) VALUES(?,?,?,?,?,?,?)",
                   (u['user_id'], b['title'], b['category'], b.get('description',''), b.get('reward',''), b.get('location',''), b.get('deadline','')))
        db.commit(); db.close()
        self._reply(200, api_json(True, msg='发布成功！'))

    def _task_accept(self, b):
        u = get_user(self._token())
        if not u: return self._reply(401, api_json(False, msg='请先登录'))

        db = get_db()
        t = db.execute("SELECT * FROM t_task WHERE task_id=?", (b['task_id'],)).fetchone()
        if not t or t['status'] != 'open': db.close(); return self._reply(200, api_json(False, msg='该任务已被接走'))
        if t['publisher_id'] == u['user_id']: db.close(); return self._reply(200, api_json(False, msg='不能接自己的任务'))
        db.execute("UPDATE t_task SET status='accepted', helper_id=?, accept_time=CURRENT_TIMESTAMP WHERE task_id=?", (u['user_id'], b['task_id']))
        db.commit(); db.close()
        self._reply(200, api_json(True, msg='接单成功！'))

    def _task_done(self, b):
        u = get_user(self._token())
        if not u: return self._reply(401, api_json(False, msg='请先登录'))
        db = get_db()
        t = db.execute("SELECT * FROM t_task WHERE task_id=?", (b['task_id'],)).fetchone()
        if not t: db.close(); return self._reply(200, api_json(False, msg='任务不存在'))
        if t['publisher_id'] != u['user_id'] and t['helper_id'] != u['user_id']:
            db.close(); return self._reply(200, api_json(False, msg='你未参与此任务'))
        db.execute("UPDATE t_task SET status='done', done_time=CURRENT_TIMESTAMP WHERE task_id=?", (b['task_id'],))
        # 信誉分：发布者和接单者各+1（不超过100），重置取消计数
        db.execute("UPDATE t_user SET points=MIN(100,points+1), cancel_count=0 WHERE user_id=?", (t['publisher_id'],))
        if t['helper_id']:
            db.execute("UPDATE t_user SET points=MIN(100,points+1), cancel_count=0 WHERE user_id=?", (t['helper_id'],))
        db.commit(); db.close()
        self._reply(200, api_json(True, msg='已完成！信誉+1'))

    def _task_cancel(self, b):
        u = get_user(self._token())
        if not u: return self._reply(401, api_json(False, msg='请先登录'))
        db = get_db()
        t = db.execute("SELECT * FROM t_task WHERE task_id=?", (b['task_id'],)).fetchone()
        if not t: db.close(); return self._reply(200, api_json(False, msg='任务不存在'))
        if t['publisher_id'] != u['user_id'] and t['helper_id'] != u['user_id']:
            db.close(); return self._reply(200, api_json(False, msg='你未参与此任务'))
        db.execute("UPDATE t_task SET status='cancelled' WHERE task_id=?", (b['task_id'],))
        # 取消者计数+1，连续3次扣5分
        db.execute("UPDATE t_user SET cancel_count=cancel_count+1 WHERE user_id=?", (u['user_id'],))
        uc = db.execute("SELECT cancel_count FROM t_user WHERE user_id=?", (u['user_id'],)).fetchone()
        if uc and uc['cancel_count'] >= 3:
            db.execute("UPDATE t_user SET points=MAX(0,points-5), cancel_count=0 WHERE user_id=?", (u['user_id'],))
            db.commit(); db.close()
            self._reply(200, api_json(True, msg='已取消，连续3次取消扣除5信誉分！'))
        else:
            db.commit(); db.close()
            self._reply(200, api_json(True, msg='已取消'))

    def _task_delete(self, b):
        u = get_user(self._token())
        if not u: return self._reply(401, api_json(False, msg='请先登录'))
        db = get_db()
        t = db.execute("SELECT * FROM t_task WHERE task_id=?", (b['task_id'],)).fetchone()
        if not t: db.close(); return self._reply(200, api_json(False, msg='任务不存在'))
        if t['publisher_id'] != u['user_id'] and t['helper_id'] != u['user_id']:
            db.close(); return self._reply(200, api_json(False, msg='你未参与此任务'))
        db.execute("DELETE FROM t_message WHERE task_id=?", (b['task_id'],))
        db.execute("DELETE FROM t_rating WHERE task_id=?", (b['task_id'],))
        db.execute("DELETE FROM t_task WHERE task_id=?", (b['task_id'],))
        db.commit(); db.close()
        self._reply(200, api_json(True, msg='已删除'))

    def _user_info(self, uid):
        cur = get_user(self._token())
        if not cur: return self._reply(401, api_json(False, msg='请先登录'))
        db = get_db()
        u = db.execute("SELECT nickname,avatar,bg,school,gender,points FROM t_user WHERE user_id=?", (uid,)).fetchone()
        if not u: db.close(); return self._reply(200, api_json(False, msg='用户不存在'))
        uid_int = int(uid)
        pub_cnt = db.execute("SELECT COUNT(*) FROM t_task WHERE publisher_id=?", (uid_int,)).fetchone()[0]
        help_cnt = db.execute("SELECT COUNT(*) FROM t_task WHERE helper_id=? AND status='done'", (uid_int,)).fetchone()[0]
        db.close()
        u = dict(u)
        u['pub_count'] = pub_cnt
        u['help_count'] = help_cnt
        self._reply(200, api_json(True, u))

    def _notify(self):
        cur = get_user(self._token())
        if not cur: return self._reply(401, api_json(False, msg='请先登录'))
        db = get_db()
        # 未读消息数
        unread = db.execute("SELECT COUNT(*) FROM t_message WHERE receiver_id=? AND is_read=0", (cur['user_id'],)).fetchone()[0]
        # 有人接了我的任务但还没查看（accepted状态且我是发布者，没有未读消息）
        new_accepts = db.execute("""SELECT COUNT(*) FROM t_task WHERE publisher_id=? AND status='accepted' 
            AND helper_id IS NOT NULL AND task_id NOT IN (SELECT task_id FROM t_message WHERE receiver_id=? AND is_read=1)""", 
            (cur['user_id'], cur['user_id'])).fetchone()[0]
        # 我的任务状态更新（被接单、完成等）
        task_updates = db.execute("""SELECT COUNT(*) FROM t_task 
            WHERE (publisher_id=? OR helper_id=?) AND status IN ('accepted','done')""",
            (cur['user_id'], cur['user_id'])).fetchone()[0]
        db.close()
        self._reply(200, api_json(True, {'unread_msg': unread, 'new_accepts': new_accepts, 'total': unread + new_accepts}))

    def _forum_posts(self):
        cur = get_user(self._token())
        if not cur: return self._reply(401, api_json(False, msg='请先登录'))
        db = get_db()
        posts = [dict(r) for r in db.execute("""SELECT p.*, p.author_id, u.nickname author_name, u.avatar author_avatar,
            (SELECT COUNT(*) FROM t_forum_reply WHERE post_id=p.post_id) reply_count
            FROM t_forum p LEFT JOIN t_user u ON p.author_id=u.user_id
            ORDER BY p.create_time DESC LIMIT 30""").fetchall()]
        # 只看同校帖子
        posts2 = []
        for p in posts:
            au = db.execute("SELECT school FROM t_user WHERE user_id=?", (p['author_id'],)).fetchone()
            if au and au['school'] == cur.get('school', ''):
                posts2.append(p)
        db.close()
        self._reply(200, api_json(True, posts2))

    def _forum_detail(self, pid):
        cur = get_user(self._token())
        if not cur: return self._reply(401, api_json(False, msg='请先登录'))
        db = get_db()
        post = dict(db.execute("""SELECT p.*, u.nickname author_name, u.avatar author_avatar, p.author_id
            FROM t_forum p LEFT JOIN t_user u ON p.author_id=u.user_id
            WHERE p.post_id=?""", (pid,)).fetchone())
        replies = [dict(r) for r in db.execute("""SELECT r.*, u.nickname author_name, u.avatar author_avatar
            FROM t_forum_reply r LEFT JOIN t_user u ON r.author_id=u.user_id
            WHERE r.post_id=? ORDER BY r.create_time""", (pid,)).fetchall()]
        # 构建嵌套结构
        reply_map = {}
        for r in replies:
            r['children'] = []
            reply_map[r['reply_id']] = r
        roots = []
        for r in replies:
            if r.get('parent_id') and r['parent_id'] in reply_map:
                reply_map[r['parent_id']]['children'].append(r)
            else:
                roots.append(r)
        db.close()
        self._reply(200, api_json(True, {'post':post, 'replies':roots}))

    def _complaints(self):
        cur = get_user(self._token())
        if not cur: return self._reply(401, api_json(False, msg='请先登录'))
        db = get_db()
        comps = [dict(r) for r in db.execute("""SELECT c.*, t.title task_title, u1.nickname target_name, u2.nickname complainant_name
            FROM t_complaint c LEFT JOIN t_task t ON c.task_id=t.task_id
            LEFT JOIN t_user u1 ON c.target_id=u1.user_id
            LEFT JOIN t_user u2 ON c.complainant_id=u2.user_id
            WHERE c.complainant_id=?
            ORDER BY c.create_time DESC LIMIT 20""", (cur['user_id'],)).fetchall()]
        db.close()
        self._reply(200, api_json(True, comps))

    def _profile_save(self, b):
        cur = get_user(self._token())
        if not cur: return self._reply(401, api_json(False, msg='请先登录'))
        db = get_db()
        db.execute("UPDATE t_user SET nickname=?,phone=?,dormitory=?,gender=?,avatar=?,bg=? WHERE user_id=?",
                   (b.get('nickname',''), b.get('phone',''), b.get('dormitory',''), b.get('gender',''), b.get('avatar','😊'), b.get('bg',''), cur['user_id']))
        db.commit(); db.close()
        self._reply(200, api_json(True, msg='保存成功'))

    def _complaint_add(self, b):
        cur = get_user(self._token())
        if not cur: return self._reply(401, api_json(False, msg='请先登录'))
        if not b.get('reason','').strip(): return self._reply(200, api_json(False, msg='请选择投诉原因'))
        db = get_db()
        db.execute("INSERT INTO t_complaint(task_id,complainant_id,target_id,reason,detail) VALUES(?,?,?,?,?)",
                   (b['task_id'], cur['user_id'], b['target_id'], b['reason'], b.get('detail','')))
        db.commit(); db.close()
        self._reply(200, api_json(True, msg='投诉已提交'))

    def _forum_create(self, b):
        cur = get_user(self._token())
        if not cur: return self._reply(401, api_json(False, msg='请先登录'))
        if not b.get('title','').strip(): return self._reply(200, api_json(False, msg='请输入标题'))
        db = get_db()
        db.execute("INSERT INTO t_forum(author_id,title,content) VALUES(?,?,?)",
                   (cur['user_id'], b['title'], b.get('content','')))
        db.commit(); db.close()
        self._reply(200, api_json(True, msg='发帖成功！'))

    def _forum_delete(self, b):
        cur = get_user(self._token())
        if not cur: return self._reply(401, api_json(False, msg='请先登录'))
        db = get_db()
        p = db.execute("SELECT author_id FROM t_forum WHERE post_id=?", (b['post_id'],)).fetchone()
        if not p: db.close(); return self._reply(200, api_json(False, msg='帖子不存在'))
        if p['author_id'] != cur['user_id']: db.close(); return self._reply(200, api_json(False, msg='只能删除自己的帖子'))
        db.execute("DELETE FROM t_forum_reply WHERE post_id=?", (b['post_id'],))
        db.execute("DELETE FROM t_forum WHERE post_id=?", (b['post_id'],))
        db.commit(); db.close()
        self._reply(200, api_json(True, msg='帖子已删除'))

    def _forum_reply(self, b):
        cur = get_user(self._token())
        if not cur: return self._reply(401, api_json(False, msg='请先登录'))
        if not b.get('content','').strip(): return self._reply(200, api_json(False, msg='请输入内容'))
        db = get_db()
        db.execute("INSERT INTO t_forum_reply(post_id,parent_id,author_id,content) VALUES(?,?,?,?)",
                   (b['post_id'], b.get('parent_id'), cur['user_id'], b['content']))
        db.commit(); db.close()
        self._reply(200, api_json(True, msg='回复成功！'))

    def _msg_inbox(self):
        cur = get_user(self._token())
        if not cur: return self._reply(401, api_json(False, msg='请先登录'))
        db = get_db()
        uid = cur['user_id']
        contacts = [dict(r) for r in db.execute("""
            SELECT cid AS contact_id, u.nickname, u.avatar, 
                   (SELECT content FROM t_message WHERE ((sender_id=? AND receiver_id=cid) OR (sender_id=cid AND receiver_id=?)) ORDER BY create_time DESC LIMIT 1) AS last_msg,
                   (SELECT create_time FROM t_message WHERE ((sender_id=? AND receiver_id=cid) OR (sender_id=cid AND receiver_id=?)) ORDER BY create_time DESC LIMIT 1) AS last_time,
                   (SELECT COUNT(*) FROM t_message WHERE receiver_id=? AND sender_id=cid AND is_read=0) AS unread
            FROM (SELECT DISTINCT CASE WHEN sender_id=? THEN receiver_id ELSE sender_id END AS cid FROM t_message WHERE sender_id=? OR receiver_id=?) t
            JOIN t_user u ON u.user_id=t.cid
        """, [uid, uid, uid, uid, uid, uid, uid, uid]).fetchall()]
        db.close()
        self._reply(200, api_json(True, contacts))

    def _msg_chat(self):
        cur = get_user(self._token())
        if not cur: return self._reply(401, api_json(False, msg='请先登录'))
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        uid = q.get('uid',[''])[0]
        if not uid: return self._reply(200, api_json(False, msg='缺少用户ID'))
        db = get_db()
        p = db.execute("SELECT nickname,avatar FROM t_user WHERE user_id=?", (uid,)).fetchone()
        if not p: db.close(); return self._reply(200, api_json(False, msg='用户不存在'))
        partner = dict(p)
        msgs = [dict(r) for r in db.execute("""SELECT * FROM t_message WHERE 
            (sender_id=? AND receiver_id=?) OR (sender_id=? AND receiver_id=?)
            ORDER BY create_time""", (cur['user_id'], uid, uid, cur['user_id'])).fetchall()]
        db.execute("UPDATE t_message SET is_read=1 WHERE receiver_id=? AND sender_id=? AND is_read=0", (cur['user_id'], uid))
        db.commit(); db.close()
        self._reply(200, api_json(True, {'partner':partner, 'msgs':msgs}))

    def _msg_delete(self):
        cur = get_user(self._token())
        if not cur: return self._reply(401, api_json(False, msg='请先登录'))
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        uid = q.get('uid',[''])[0]
        if not uid: return self._reply(200, api_json(False, msg='缺少参数'))
        db = get_db()
        db.execute("DELETE FROM t_message WHERE (sender_id=? AND receiver_id=?) OR (sender_id=? AND receiver_id=?)",
                   (cur['user_id'], uid, uid, cur['user_id']))
        db.commit(); db.close()
        self._reply(200, api_json(True, msg='已删除'))

    def _task_detail(self, tid):
        cur = get_user(self._token())
        if not cur: return self._reply(401, api_json(False, msg='请先登录'))
        db = get_db()
        t = db.execute("""SELECT t.*, u.nickname pub_name, u.avatar pub_avatar, h.nickname help_name, h.avatar help_avatar
            FROM t_task t LEFT JOIN t_user u ON t.publisher_id=u.user_id LEFT JOIN t_user h ON t.helper_id=h.user_id
            WHERE t.task_id=?""", (tid,)).fetchone()
        db.close()
        if t: self._reply(200, api_json(True, dict(t)))
        else: self._reply(200, api_json(False, msg='任务不存在'))

    def _msgs(self):
        u = get_user(self._token())
        if not u: return self._reply(401, api_json(False, msg='请先登录'))
        tid = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).get('task_id',[''])[0]
        db = get_db()
        msgs = [dict(r) for r in db.execute("""SELECT m.*, u.nickname sender_name FROM t_message m
            JOIN t_user u ON m.sender_id=u.user_id WHERE m.task_id=? ORDER BY m.create_time""", (tid,)).fetchall()]
        db.execute("UPDATE t_message SET is_read=1 WHERE task_id=? AND receiver_id=?", (tid, u['user_id']))
        db.commit(); db.close()
        self._reply(200, api_json(True, msgs))

    def _msg_send(self, b):
        u = get_user(self._token())
        if not u: return self._reply(401, api_json(False, msg='请先登录'))
        if not b.get('content','').strip(): return self._reply(200, api_json(False, msg='请输入消息'))
        db = get_db()
        db.execute("INSERT INTO t_message(task_id,sender_id,receiver_id,content) VALUES(?,?,?,?)",
                   (b.get('task_id',0), u['user_id'], b['receiver_id'], b['content']))
        db.commit(); db.close()
        self._reply(200, api_json(True, msg='发送成功'))

    def _rating(self, b):
        u = get_user(self._token())
        if not u: return self._reply(401, api_json(False, msg='请先登录'))
        try:
            db = get_db()
            db.execute("INSERT INTO t_rating(task_id,rater_id,rated_id,score,comment) VALUES(?,?,?,?,?)",
                       (b['task_id'], u['user_id'], b['rated_id'], b['score'], b.get('comment','')))
            db.commit(); db.close()
            self._reply(200, api_json(True, msg='评价成功！'))
        except sqlite3.IntegrityError:
            self._reply(200, api_json(False, msg='你已经评价过了'))

    def log_message(self, *a): pass

if __name__ == '__main__':
    print('=' * 45)
    print('  🏫 校园互助平台 — CampusHelper v2')
    print('  梁添皓 (LTH) | 重庆邮电大学')
    print('  SQLite 零配置版')
    print('=' * 45)
    print('  访问: http://localhost:9000')
    print('  测试账号: 2756293642 / 123456 | 20位同学已在线')
    print('=' * 45)
    print('  ✅ 就绪，浏览器打开 http://localhost:9000')
    http.server.HTTPServer(('0.0.0.0', int(os.environ.get('PORT', 9000))), Handler).serve_forever()
