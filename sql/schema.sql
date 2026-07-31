-- ============================================
-- 校园互助平台 — 数据库设计
-- CampusHelper — 梁添皓 (LTH)
-- ============================================

CREATE DATABASE IF NOT EXISTS CampusHelper
CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE CampusHelper;

-- 1. 用户表
DROP TABLE IF EXISTS t_user;
CREATE TABLE t_user (
    user_id     INT AUTO_INCREMENT PRIMARY KEY,
    username    VARCHAR(30)  NOT NULL UNIQUE COMMENT '用户名/学号',
    password    VARCHAR(64)  NOT NULL COMMENT '密码(SHA256)',
    nickname    VARCHAR(30)  NOT NULL COMMENT '昵称',
    avatar      VARCHAR(10)  DEFAULT '😊' COMMENT '头像emoji',
    phone       VARCHAR(15)  COMMENT '手机号',
    dormitory   VARCHAR(50)  COMMENT '宿舍楼栋',
    points      INT DEFAULT 100 COMMENT '信誉积分',
    create_time DATETIME DEFAULT NOW(),
    INDEX idx_username (username)
) COMMENT '用户表';

-- 2. 任务表
DROP TABLE IF EXISTS t_task;
CREATE TABLE t_task (
    task_id     INT AUTO_INCREMENT PRIMARY KEY,
    publisher_id INT NOT NULL COMMENT '发布者',
    title       VARCHAR(100) NOT NULL COMMENT '任务标题',
    category    VARCHAR(20)  NOT NULL COMMENT '分类:快递/打印/问询/维修/拼车/其他',
    description TEXT COMMENT '任务描述',
    reward      VARCHAR(50)  COMMENT '报酬(如:一杯奶茶/10元)',
    location    VARCHAR(100) COMMENT '地点',
    status      VARCHAR(10)  DEFAULT 'open' COMMENT 'open/accepted/done/cancelled',
    helper_id   INT          COMMENT '接单者',
    create_time DATETIME DEFAULT NOW(),
    accept_time DATETIME,
    done_time   DATETIME,
    FOREIGN KEY (publisher_id) REFERENCES t_user(user_id),
    FOREIGN KEY (helper_id) REFERENCES t_user(user_id),
    INDEX idx_status (status),
    INDEX idx_category (category)
) COMMENT '互助任务表';

-- 3. 消息表
DROP TABLE IF EXISTS t_message;
CREATE TABLE t_message (
    msg_id      INT AUTO_INCREMENT PRIMARY KEY,
    task_id     INT NOT NULL COMMENT '关联任务',
    sender_id   INT NOT NULL COMMENT '发送者',
    receiver_id INT NOT NULL COMMENT '接收者',
    content     TEXT NOT NULL COMMENT '消息内容',
    create_time DATETIME DEFAULT NOW(),
    is_read     TINYINT DEFAULT 0 COMMENT '0未读/1已读',
    FOREIGN KEY (task_id) REFERENCES t_task(task_id),
    FOREIGN KEY (sender_id) REFERENCES t_user(user_id),
    FOREIGN KEY (receiver_id) REFERENCES t_user(user_id),
    INDEX idx_task (task_id),
    INDEX idx_receiver (receiver_id, is_read)
) COMMENT '消息表';

-- 4. 评价表
DROP TABLE IF EXISTS t_rating;
CREATE TABLE t_rating (
    rating_id   INT AUTO_INCREMENT PRIMARY KEY,
    task_id     INT NOT NULL,
    rater_id    INT NOT NULL COMMENT '评价者',
    rated_id    INT NOT NULL COMMENT '被评价者',
    score       TINYINT NOT NULL COMMENT '评分1-5',
    comment     VARCHAR(200) COMMENT '评语',
    create_time DATETIME DEFAULT NOW(),
    FOREIGN KEY (task_id) REFERENCES t_task(task_id),
    FOREIGN KEY (rater_id) REFERENCES t_user(user_id),
    FOREIGN KEY (rated_id) REFERENCES t_user(user_id),
    UNIQUE KEY uk_task_rater (task_id, rater_id)
) COMMENT '评价表';

-- 插入测试数据
INSERT INTO t_user (username, password, nickname, avatar, phone, dormitory) VALUES
('2024214692', SHA2('123456', 256), '梁添皓', '👨‍💻', '15778570058', '竹园3栋'),
('2024214001', SHA2('123456', 256), '张三', '😎', '13800000001', '竹园5栋'),
('2024214002', SHA2('123456', 256), '李四', '🤗', '13800000002', '兰园2栋'),
('2024214003', SHA2('123456', 256), '王五', '🤖', '13800000003', '菊园1栋');

INSERT INTO t_task (publisher_id, title, category, description, reward, location) VALUES
(2, '帮忙取个快递', '快递', '菜鸟驿站3号柜，取一个中通快递，送到竹园5栋楼下', '一杯奶茶', '菜鸟驿站→竹园5栋'),
(3, '帮忙打印资料', '打印', '10页PDF需要打印，黑白即可，送到图书馆3楼', '5元', '图书馆3楼'),
(4, '电脑连不上校园网求助', '问询', 'Windows11突然连不上校园网了，求大佬远程或上门看看', '请喝咖啡', '菊园1栋'),
(2, '周六拼车去解放碑', '拼车', '周六下午2点出发，还有2个位置，滴滴拼车AA', 'AA制', '学校南门'),
(3, '求帮带饭', '其他', '今天不太舒服，求帮忙从食堂带一份饭到兰园2栋', '帮忙带饭费5元', '兰园2栋');
