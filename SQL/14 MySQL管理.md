



































































# MySQL管理

## 一.系统数据库

MySQL8.0数据库安装完成后，自带了一下四个数据库，具体作用如下：

| 数据                 | 含义                                                         |
| -------------------- | ------------------------------------------------------------ |
| `mysql`              | 存储MySQL服务器正常运行所需要的各种信息 （时区、慢日志、主从复制、用 户、权限等） |
| `information_schema` | 提供了访问数据库元数据的各种表、视图以及存储函数，包含数据库、表、字段类型及访问权限等 |
| `performance_schema` | 为MySQL服务器运行时状态提供了一个底层监控功能，主要用于收集数据库服务器性能参数，例如加锁情况、二进制日志等 |
| `sys`                | 包含了一系列方便 DBA 和开发人员利用 performance_schema 性能数据库进行性能调优和诊断的视图 |



## 二.常用工具

直接在命令行使用即可，不需要连接后进入mysql内执行。

### (1) mysql

**用途**：mysql的客户端工具。使用`-e`选项可以在命令行执行SQL语句，而不用连接到MySQL数据库再执行，对于一些批处理脚本， 这种方式尤其方便。

```sql
-- 语法 ：    
    mysql [options] [database]
-- 常用选项 ： 
    -u, --user=name         #指定用户名
    -p, --password[=name]           #指定密码
    -h, --host=name         #指定服务器IP或域名
    -P, --port=port             #指定连接端口
    -e, --execute=name          #执行SQL语句并退出
-- 可以通过如下命令查看详细用法
	mysql --help
```

<img src="https://longweixu-1317485828.cos.ap-guangzhou.myqcloud.com/blog_img/image-20250703153053527.png" alt="image-20250703153053527" style="zoom:50%;" />

### (2) mysqladmin

**用途**：mysqladmin是一个执行管理操作的客户端程序。可以用它来检查服务器的配置和当前状态、创建并删除数据库等。

```sql
-- 语法 ：    
    mysqladmin [options] command ...
-- 常用选项 ： 
    -u, --user=name         #指定用户名
    -p, --password[=name]           #指定密码
    -h, --host=name         #指定服务器IP或域名
    -P, --port=port             #指定连接端口
-- 可以通过如下命令查看详细用法
	mysqladmin --help
```

<img src="https://longweixu-1317485828.cos.ap-guangzhou.myqcloud.com/blog_img/image-20250703153638530.png" alt="image-20250703153638530" style="zoom:50%;" />

### (3) mysqlbinlog

**用途**：由于服务器生成的二进制日志文件以二进制格式保存，所以如果查看这些文件，就需要使用到mysqlbinlog日志管理工具。

```sql
-- 语法 ：    
	mysqlbinlog [options]  log-files1 log-files2 ...
-- 选项 ： 
	-d, --database=name        #  指定数据库名称，只列出指定的数据库相关操作。
	-o, --offset= #            #  忽略掉日志中的前n行命令。
	-r,--result-file=name      #  将输出的文本格式日志输出到指定文件。
	-s, --short-form           #  显示简单格式， 省略掉一些信息。
    --start-datatime=date1  --stop-datetime=date2  # 指定日期间隔内的所有日志
	--start-position=pos1 --stop-position=pos2     # 指定位置间隔内的所有日志。
-- 可以通过如下命令查看详细用法
	mysqlbinlog --help


```

<img src="https://longweixu-1317485828.cos.ap-guangzhou.myqcloud.com/blog_img/image-20250703154713892.png" alt="image-20250703154713892" style="zoom:50%;" />

### (4) mysqlshow

**用途**：mysqlshow是一个客户端对象查找工具，可以用来很快地查找存在哪些数据库、数据库中的表、表中的列或者索 引。

```sql
-- 语法 ：    
    mysqlshow [options] [db_name [table_name [col_name]]]
-- 选项 ： 
    --count     -- 显示数据库及表的统计信息（数据库，表 均可以不指定）
    -i      -- 显示指定数据库或者指定表的状态信息
-- 可以通过如下命令查看详细用法
	mysqlshow --help
```

<img src="https://longweixu-1317485828.cos.ap-guangzhou.myqcloud.com/blog_img/image-20250703155406340.png" alt="image-20250703155406340" style="zoom:60%;" />

### (5) mysqldump

**用途**：mysqldump 客户端工具用来备份数据库或在不同数据库之间进行数据迁移。备份内容包含创建表，及插入表的SQL语句

```sql
-- 语法 ：    
    mysqldump [options] db_name [tables]
    mysqldump [options] --database/-B db1 [db2 db3...]
    mysqldump [options] --all-databases/-A
-- 连接选项 ：  
    -u, --user=name                 指定用户名
    -p, --password[=name]           指定密码
    -h, --host=name                 指定服务器ip或域名
    -P, --port=#                    指定连接端口
-- 输出选项：
    --add-drop-database         在每个数据库创建语句前加上 drop database 语句
    --add-drop-table            在每个表创建语句前加上 drop table 语句,默认开启;不开启 (--skip-add-drop-table)
    -n, --no-create-db          不包含数据库的创建语句
    -t, --no-create-info        不包含数据表的创建语句
    -d --no-data                不包含数据
    -T, --tab=name             自动生成两个文件：一个.sql文件，创建表结构的语句；一
个.txt文件，数据文件
-- 可以通过如下命令查看详细用法
	mysqldump --help
```

![image-20250703155556262](https://longweixu-1317485828.cos.ap-guangzhou.myqcloud.com/blog_img/image-20250703155556262.png)

![image-20250703155616619](https://longweixu-1317485828.cos.ap-guangzhou.myqcloud.com/blog_img/image-20250703155616619.png)

### (6) mysqlimport

**用途**：mysqlimport 是客户端数据**导入**工具，用来导入mysqldump 加 `-T` 参数后导出的`txt`文件

```sql
-- 语法 ：    
	mysqlimport [options]  db_name  textfile1  [textfile2...]
-- 可以通过如下命令查看详细用法
	mysqlimport --help

```



### (7) source

**用途**：source指令用来导入sql文件.需要在mysql命令行中执行。

```sql
-- 语法 ：    
	source 文件路径/xxxxx.sql
```

![image-20250703160217438](https://longweixu-1317485828.cos.ap-guangzhou.myqcloud.com/blog_img/image-20250703160217438.png)

