-- 删除数据库
DROP DATABASE IF EXISTS memorial_system;

-- 创建数据库
CREATE DATABASE memorial_system
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE memorial_system;

-- 用户表（避免使用 User 关键字）
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    id_card VARCHAR(18) UNIQUE NOT NULL,
    password VARCHAR(50) NOT NULL
);

-- 墓地表（已去掉 location_name）
CREATE TABLE grave (
    id INT AUTO_INCREMENT PRIMARY KEY,
    photo VARCHAR(255),     -- 图片路径
    address VARCHAR(255)    -- 完整地址（地名 + 具体位置）
);

-- 亲属表
CREATE TABLE family (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    name VARCHAR(50) NOT NULL,
    generation INT,   -- 辈份（数字越小越靠前）
    grave_id INT,

    FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE CASCADE,

    FOREIGN KEY (grave_id) REFERENCES grave(id)
        ON DELETE SET NULL
);