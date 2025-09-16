

# MySQL性能分析

假如我们需要对SQL进行优化，我们就必须对他足够的了解，比如 对哪一类SQL进行优化（增删改查）？每一条SQL的性能怎样（执行耗时）？接下来我们来学习一下常见的几种SQL性能分析手段~

## 一.SQL执行频率

我们可以在使用`use 数据库名`命令切换到指定数据库之后，通过 `show [session | global] status` 命令可以查看服务器状态信息。  


<img src="https://longweixu-1317485828.cos.ap-guangzhou.myqcloud.com/blog_img/image-20250701161824734.png" alt="image-20250701161824734" style="zoom:50%;" />

或者直接使用如下指令，模糊匹配查询当前数据库的`INSERT、UPDATE、DELETE、SELECT`的访问频次：

```sql
-- session 是查看当前会话
-- global 是查询全局数据
SHOW  GLOBAL STATUS LIKE  'Com_______';
```

<img src="https://longweixu-1317485828.cos.ap-guangzhou.myqcloud.com/blog_img/image-20250701163205207.png" alt="image-20250701163205207" style="zoom:50%;" />

通过上述指令，我们可以查看到当前数据库到底是以查询为主，还是以增删改为主，从而为数据库优化提供参考依据。 **如果是以查询为主，那么就要考虑对数据库的索引进行优化了**。如果是以增删改为主，我们可以考虑使用其他手段对其进行优化。

假设我们知道了数据库以查询为主，**我们又该如何定位针对于哪些查询语句进行优化呢**？ 对此我们可以借助于慢查询日志。





## 二.慢查询日志

慢查询日志记录了**执行时间超过指定参数（long_query_time，单位：秒，默认10秒）的所有 SQL语句的日志**。 MySQL的慢查询日志**默认没有开启**，需要我们手动的开启，我们可以查看一下系统变量 `slow_query_log`。  
<img src="https://longweixu-1317485828.cos.ap-guangzhou.myqcloud.com/blog_img/image-20250701164025134.png" alt="image-20250701164025134" style="zoom:50%;" />



在 MySQL 中配置和使用慢查询日志的步骤如下：

### **一、配置慢查询日志**

#### 1\. **核心参数说明**

* `slow_query_log`：启用/禁用慢查询日志（1/ON 或 0/OFF）
* `slow_query_log_file`：指定日志文件路径
* `long_query_time`：定义“慢查询”阈值（单位：秒，支持小数如 0.5）
* `log_queries_not_using_indexes`：记录未使用索引的查询（可选）
* `log_output`：日志输出方式（默认 FILE，可选 TABLE）



#### 2\. **动态配置（临时生效）**

```sql
-- 启用慢查询日志
SET GLOBAL slow_query_log = 'ON';

-- 设置日志文件路径
SET GLOBAL slow_query_log_file = '/var/lib/mysql/slow.log';

-- 定义慢查询时间阈值（示例：超过 1 秒的查询）
SET GLOBAL long_query_time = 1;

-- 记录未使用索引的查询（可选）
SET GLOBAL log_queries_not_using_indexes = 'ON';

```



#### 3\. **永久配置（修改配置文件）**

编辑 MySQL 配置文件 `my.cnf`（Linux）或 `my.ini`（Windows）：

```sql
[mysqld]
slow_query_log = 1
slow_query_log_file = /var/lib/mysql/slow.log
long_query_time = 1
log_queries_not_using_indexes = 1

```

**重启 MySQL 服务**使配置生效。





### **二、使用与分析慢查询日志**

#### 1\. **查看日志内容**

```sql
# 直接查看日志文件
cat /var/lib/mysql/slow.log

# 按执行时间排序查看
mysqldumpslow -s t /var/lib/mysql/slow.log

```



#### 2\. **工具推荐**

* **内置工具**：`mysqldumpslow`（统计高频慢查询）

```sql
mysqldumpslow -s t -t 10 /path/to/slow.log

```

* **第三方工具**：`pt-query-digest`（Percona Toolkit，提供详细分析）

```sql
pt-query-digest /var/lib/mysql/slow.log > analysis.txt
```



### **三、注意事项**

1.  **性能影响**：长期开启慢查询日志可能轻微增加 I/O 负载。
2.  **日志管理**：定期清理或归档日志文件，避免磁盘占满。
3.  **阈值优化**：根据业务场景调整 `long_query_time`（生产环境建议从 1-2 秒开始）。
4.  **索引监控**：若启用 `log_queries_not_using_indexes`，需结合索引优化策略。



### 四、使用示例

```sql
-- 启用慢查询日志
SET GLOBAL slow_query_log = 'ON';

-- 设置日志文件路径（Mac通常使用以下路径）
SET GLOBAL slow_query_log_file = '/usr/local/mysql/data/slow.log';

-- 设置慢查询阈值为2秒
SET GLOBAL long_query_time = 2;

-- 记录未使用索引的查询（可选）
SET GLOBAL log_queries_not_using_indexes = 'ON';

-- 验证设置
SHOW VARIABLES LIKE 'slow_query%';
SHOW VARIABLES LIKE 'long_query_time';
```



```sql
-- 创建测试数据库
CREATE DATABASE IF NOT EXISTS slow_query_test;
USE slow_query_test;

-- 创建测试表
CREATE TABLE large_data_table (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100),
    age INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    random_data TEXT
);

-- 插入大量测试数据（约10万行）
DELIMITER //
CREATE PROCEDURE insert_large_data()
BEGIN
    DECLARE i INT DEFAULT 0;
    WHILE i < 100000 DO
        INSERT INTO large_data_table (name, email, age, random_data)
        VALUES (
            CONCAT('User_', i),
            CONCAT('user', i, '@example.com'),
            FLOOR(RAND() * 100),
            REPEAT(CONCAT('Random data ', i, ' '), 100)
        );
        SET i = i + 1;
    END WHILE;
END //
DELIMITER ;

-- 执行存储过程插入数据（这需要一些时间）
CALL insert_large_data();
```

插入完后是这样的

<img src="https://longweixu-1317485828.cos.ap-guangzhou.myqcloud.com/blog_img/image-20250701165905902.png" alt="image-20250701165905902" style="zoom:50%;" />

准备执行慢查询

```sql
-- 确保这是一个会超过2秒的查询
-- 在大量数据上执行全表扫描和复杂计算
SELECT l1.id, l1.name, l2.email, AVG(l1.age), COUNT(*)
FROM large_data_table l1
JOIN large_data_table l2 ON l1.id = l2.id
WHERE l1.age > 50 AND l2.name LIKE '%5%'
GROUP BY l1.id, l1.name, l2.email
ORDER BY AVG(l1.age) DESC
LIMIT 1000;
```

不过可能这个数据查询不会超过2s，但是没关系，下面这个一定会超过2s

```sql
-- 这个查询会强制休眠2.1秒，肯定会被记录
SELECT SLEEP(2.1);
```

在终端中查看慢查询日志：

```sql
sudo cat /usr/local/mysql/data/slow.log
```

<img src="https://longweixu-1317485828.cos.ap-guangzhou.myqcloud.com/blog_img/image-20250701171112733.png" alt="image-20250701171112733" style="zoom:50%;" />

从我的慢查询日志来看，查询只耗时 0.23 秒（Query_time: 0.232602），没有达到我设置的 2 秒阈值，所以虽然查询被记录了（可能是因为我开启了 `log_queries_not_using_indexes`），但它不会被标记为慢查询。

所以我重新使用了一下`SELECT SLEEP(2.1);`

<img src="https://longweixu-1317485828.cos.ap-guangzhou.myqcloud.com/blog_img/image-20250701171554218.png" alt="image-20250701171554218" style="zoom:50%;" />

如此，通过慢查询日志，我们就可以具体的定位出执行效率比较低的SQL，从而有针对性的进行优化。





## 三.profile详情

`show profiles` 能够帮助我们在做SQL优化时**了解到时间都耗费到哪里去了**。**相对于慢查询日志只可以查看超过指定时间的SQL，它可以帮助我们查看任意时间耗费的SQL执行情况**。

不过，在使用之前，我们需要通过have_profiling 参数，查看到当前MySQL是否支持profile操作。如果是支持 profile操作的，我们可能还需要手动打开该操作。

```sql
-- 1.查看当前MySQL是否支持profile操作
SELECT  @@have_profiling ;

-- 2.开启profile操作
-- session 当前会话
-- global 全局数据
-- 0 - 关闭，1 - 开启
SET [ session | global ]  profiling = 1;
```

<img src="https://longweixu-1317485828.cos.ap-guangzhou.myqcloud.com/blog_img/image-20250701174654368.png" alt="image-20250701174654368" style="zoom:50%;" />

打开开关后，我们所执行的SQL语句，都会被记录执行时间耗费。我们直接执行如下的SQL语句进行测试：

```sql
select * from account;
select * from account where id = 1;

```

然后查看**每一条SQL的耗时基本情况**

```sql
show profiles;
```

<img src="https://longweixu-1317485828.cos.ap-guangzhou.myqcloud.com/blog_img/image-20250701175128407.png" alt="image-20250701175128407" style="zoom:50%;" />

查看**指定**query_id的SQL语句**各个阶段的耗时情况**

```sql
show profile for query query_id;
```

<img src="https://longweixu-1317485828.cos.ap-guangzhou.myqcloud.com/blog_img/image-20250701175443007.png" alt="image-20250701175443007" style="zoom:50%;" />

查看**指定**query_id的SQL语句**CPU的使用情况**

```sql
show profile cpu for query query_id;
```

<img src="https://longweixu-1317485828.cos.ap-guangzhou.myqcloud.com/blog_img/image-20250701175831479.png" alt="image-20250701175831479" style="zoom:50%;" />





## 四.explain执行计划

通过上述手段我们只能获悉SQL语句的执行耗时情况，它对于SQL的性能只能进行粗略的判断。我们还可以通过 `EXPLAIN` 或者 `DESC`命令获取 MySQL **如何执行 SELECT 语句的信息**，包括在 SELECT 语句执行过程中表如何连接和连接的顺序，据此更加准确的判断SQL语句的性能。

* 使用语法

```sql
-- 直接在select语句之前加上关键字 explain 或 desc
EXPLAIN SELECT 字段列表 FROM 表名 WHERE 条件...;
```

<img src="https://longweixu-1317485828.cos.ap-guangzhou.myqcloud.com/blog_img/image-20250701181127714.png" alt="image-20250701181127714" style="zoom:50%;" />

Explain 执行计划中**各个字段的含义**:

| 字段           | 含义                                                         |
| -------------- | ------------------------------------------------------------ |
| `id`           | select查询的序列号，表示**查询中执行select子句或者是操作表的顺序** (id相同，执行顺序从上到下；id不同，值越大，越先执行)。 |
| `select_type`  | 表示 SELECT 的类型，常见的取值有 SIMPLE（简单表，即不使用表连接 或者子查询）、PRIMARY（主查询，即外层的查询）、 UNION（UNION 中的第二个或者后面的查询语句）、 SUBQUERY（SELECT/WHERE之后包含了子查询）等 |
| `type`         | 表示连接类型，性能**由好到差**的连接类型为NULL、system、const、 eq_ref、ref、range、 index、all 。 |
| `possible_key` | 在这张表上**可能会使用到**的索引，一个或多个。               |
| `key`          | **实际使用的**索引，如果为NULL，则没有使用索引。             |
| `key_len`      | 表示索引中使用的字节数， 该值为索引字段最大可能长度，并非实际使用长度，在不损失精确性的前提下， 长度越短越好 。 |
| `rows`         | MySQL认为必须要执行查询的行数，在innodb引擎的表中，是一个估计值， 可能并不总是准确的。 |
| `filtered`     | 表示返回结果的行数占需读取行数的百分比， filtered 的值越大越好。 |

* 对于`type`字段值补充说明：
  * `NULL`：一般不太可能优化到NULL,除非在查询的时候**不访问任何表**，比如`Select 'A'`
  * `system`：一般出现在**访问系统表**时
  * `const`：一般出现在**使用主键或者唯一索引访问**时
  * `ref`：一般出现在**使用非唯一性索引访问**时
  * `range`：一般出现在**使用了非唯一索引, 但是范围匹配, 比如age > 18**

