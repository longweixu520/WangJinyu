# Java入职必知必会：MyBatis动态SQL完全指南

## 引言

动态SQL是MyBatis最强大的特性之一，它允许开发者根据不同条件灵活构建SQL语句。掌握动态SQL能显著提升开发效率，减少代码冗余，是Java开发者必备的核心技能。本文将全面介绍MyBatis中动态SQL的各种用法和最佳实践。

## 一、动态SQL基础概念

### 1. 什么是动态SQL？

动态SQL是一种根据运行时条件动态构建SQL语句的技术。它解决了传统JDBC中需要手动拼接SQL字符串的痛点：

- 避免繁琐的字符串拼接
- 防止SQL注入风险
- 提高SQL可维护性
- 使SQL语句更加清晰易读

### 2. 动态SQL应用场景

- 条件查询（WHERE子句动态变化）
- 批量操作（INSERT/UPDATE/DELETE）
- 动态表名/列名
- 根据不同权限构建不同SQL

## 二、核心动态SQL标签详解

### 1. `<if>`标签：条件判断

#### 基本语法
```xml
<if test="判断条件">
    SQL片段
</if>
```

#### 类型判断示例
```xml
<!-- 数值类型 -->
<if test="status != null">
    AND status = #{status}
</if>

<!-- 字符串类型 -->
<if test="username != null and username != ''">
    AND username = #{username}
</if>

<!-- 集合类型 -->
<if test="ids != null and ids.size() > 0">
    AND id IN 
    <foreach collection="ids" item="id" open="(" close=")" separator=",">
        #{id}
    </foreach>
</if>

<!-- 布尔类型 -->
<if test="isActive">
    AND active = 1
</if>
```

#### 注意事项
- Integer类型判断空值时，0会被当作非空
- 字符串比较时建议使用`.toString()`方法
- 复杂表达式可以使用`and`/`or`逻辑运算符

### 2. `<where>`标签：智能WHERE子句

#### 基本语法
```xml
<where>
    <!-- 条件判断 -->
</where>
```

#### 示例
```xml
<select id="findUsers" resultType="User">
    SELECT * FROM user
    <where>
        <if test="name != null">
            AND name = #{name}
        </if>
        <if test="age != null">
            AND age = #{age}
        </if>
    </where>
</select>
```

#### 特性
- 自动去除开头的AND/OR
- 无有效条件时不会生成WHERE关键字
- 可与`<if>`完美配合

### 3. `<set>`标签：智能UPDATE

#### 基本语法
```xml
<set>
    <!-- 更新字段 -->
</set>
```

#### 示例
```xml
<update id="updateUser">
    UPDATE user
    <set>
        <if test="name != null">name=#{name},</if>
        <if test="age != null">age=#{age},</if>
        <if test="email != null">email=#{email},</if>
    </set>
    WHERE id=#{id}
</update>
```

#### 特性
- 自动去除末尾的逗号
- 无有效更新字段时会报错
- 适合部分字段更新场景

### 4. `<choose>`标签：条件选择

#### 基本语法
```xml
<choose>
    <when test="条件1">SQL1</when>
    <when test="条件2">SQL2</when>
    <otherwise>默认SQL</otherwise>
</choose>
```

#### 示例
```xml
<select id="findActiveUsers" resultType="User">
    SELECT * FROM user
    WHERE
    <choose>
        <when test="isAdmin">
            status = 'ADMIN'
        </when>
        <when test="isVip">
            status = 'VIP'
        </when>
        <otherwise>
            status = 'NORMAL'
        </otherwise>
    </choose>
</select>
```

#### 特性
- 类似Java的switch-case结构
- 只会执行第一个满足条件的when
- otherwise是可选的默认分支

### 5. `<foreach>`标签：循环遍历

#### 基本语法
```xml
<foreach collection="集合" item="元素" index="索引" 
         open="开始符" close="结束符" separator="分隔符">
    #{元素}
</foreach>
```

#### 批量插入示例
```xml
<insert id="batchInsert">
    INSERT INTO user(name, age) VALUES
    <foreach collection="users" item="user" separator=",">
        (#{user.name}, #{user.age})
    </foreach>
</insert>
```

#### IN查询示例
```xml
<select id="findByIds" resultType="User">
    SELECT * FROM user
    WHERE id IN
    <foreach collection="ids" item="id" open="(" close=")" separator=",">
        #{id}
    </foreach>
</select>
```

#### 批量更新示例
```xml
<update id="batchUpdate">
    <foreach collection="users" item="user" separator=";">
        UPDATE user
        SET name=#{user.name}, age=#{user.age}
        WHERE id=#{user.id}
    </foreach>
</update>
```

#### 特性
- 支持List、Set、Array、Map等多种集合类型
- 批量操作时注意数据库对语句长度的限制
- 大量数据时考虑分批次处理

### 6. `<trim>`标签：智能修剪

#### 基本语法
```xml
<trim prefix="前缀" suffix="后缀" 
      prefixOverrides="去除前缀" suffixOverrides="去除后缀">
    SQL片段
</trim>
```

#### 替代WHERE示例
```xml
<trim prefix="WHERE" prefixOverrides="AND|OR">
    <if test="name != null">AND name=#{name}</if>
    <if test="age != null">OR age=#{age}</if>
</trim>
```

#### 替代SET示例
```xml
<trim prefix="SET" suffixOverrides=",">
    <if test="name != null">name=#{name},</if>
    <if test="age != null">age=#{age},</if>
</trim>
```

#### 特性
- 比`<where>`和`<set>`更灵活
- 可以自定义前后缀和需要去除的字符
- 适合复杂SQL场景

## 三、高级用法与最佳实践

### 1. 动态表名/列名

```xml
<select id="queryByTable" resultType="map">
    SELECT * FROM ${tableName}
    WHERE 
    <foreach collection="columns" item="col" separator=" AND ">
        ${col} = #{values[${col}]}
    </foreach>
</select>
```

### 2. 可重用的SQL片段

```xml
<sql id="userColumns">id,name,age,email</sql>

<select id="selectUsers" resultType="User">
    SELECT <include refid="userColumns"/>
    FROM user
</select>
```

### 3. 复杂条件组合

```xml
<select id="searchUsers" resultType="User">
    SELECT * FROM user
    <where>
        <if test="name != null">
            AND name LIKE CONCAT('%',#{name},'%')
        </if>
        <if test="minAge != null or maxAge != null">
            AND age BETWEEN 
            <choose>
                <when test="minAge != null">#{minAge}</when>
                <otherwise>0</otherwise>
            </choose>
            AND
            <choose>
                <when test="maxAge != null">#{maxAge}</when>
                <otherwise>200</otherwise>
            </choose>
        </if>
    </where>
</select>
```

### 4. 最佳实践建议

1. **性能考虑**：
   - 避免在循环中嵌套过多动态SQL
   - 大量数据批量操作时分批处理
   - 合理使用索引字段的条件

2. **可维护性**：
   - 保持SQL格式清晰
   - 复杂SQL适当添加注释
   - 提取公共SQL片段重用

3. **安全性**：
   - 表名/列名动态化时做好过滤
   - 避免直接拼接用户输入
   - 使用#{}防止SQL注入

4. **测试建议**：
   - 覆盖所有条件分支
   - 测试边界条件
   - 验证生成的SQL是否符合预期

## 四、常见问题解决方案

### 1. 条件判断失效问题
- **数值0被忽略**：`<if test="status != null">`会忽略status=0的情况
- **解决方案**：对基本类型使用包装类，或明确判断`status != null or status == 0`

### 2. 批量操作性能问题
- **问题**：一次性操作太多数据导致性能下降
- **解决方案**：分批次处理，每批100-1000条

### 3. 特殊符号处理
- **问题**：XML中的特殊符号(<,>,&)需要转义
- **解决方案**：使用CDATA包裹或转义字符
```xml
<![CDATA[ WHERE age < 18 ]]>
```

### 4. 动态SQL调试
- **查看生成SQL**：
  - 开启MyBatis日志(配置log4j.logger.org.apache.ibatis=DEBUG)
  - 使用MyBatis插件(如MyBatis Log Plugin)

## 结语

MyBatis动态SQL是处理复杂查询和灵活数据操作的强大工具。通过合理运用各种动态标签，可以编写出既灵活又高效的SQL语句。掌握本文介绍的内容，你就能应对日常开发中绝大多数SQL场景。记住：良好的SQL设计应该兼顾性能、可读性和可维护性。