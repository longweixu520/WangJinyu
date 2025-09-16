# quartz框架的使用

## 一、架构图

![分布式定时任务鼻祖Quartz架构图](https://longweixu-1317485828.cos.ap-guangzhou.myqcloud.com/blog_img/%E5%88%86%E5%B8%83%E5%BC%8F%E5%AE%9A%E6%97%B6%E4%BB%BB%E5%8A%A1%E9%BC%BB%E7%A5%96Quartz%E6%9E%B6%E6%9E%84%E5%9B%BE.png)

Quartz 的核心类有以下三部分：

- 任务 Job ： 需要实现的任务类，实现execute()方法，执行后完成任务。
- 触发器 Trigger ： 包括SimpleTrigger和CronTrigger。
- 调度器 Scheduler ：任务调度器，负责基于Trigger触发器，来执行 Job任务。





## 二、引入依赖

```java
		<dependency>
      <groupId>org.quartz-scheduler</groupId>
      <artifactId>quartz</artifactId>
      <version>2.3.2</version>
    </dependency>
    <dependency>
      <groupId>org.springframework</groupId>
      <artifactId>spring-context-support</artifactId>
      <version>5.3.27</version>
    </dependency>
```





## 三、使用过程

#### 1、创建调度器

```java
Scheduler sched = new StdSchedulerFactory().getScheduler();  //springboot项目中可以直接注入
```



#### 2、创建任务和触发器

```java
@Component
public class TestJob  implements Job {

    @Override
    public void execute(JobExecutionContext jobExecutionContext) throws JobExecutionException {
                 System.out.println("TestJob 执行了");
    }

}
```

```java
JobDetail job = newJob(TestJob.class)
                .withIdentity("myJob", "group1")
                .build();
        Trigger trigger = newTrigger()
                .withIdentity("myTrigger", "group1")
                .startNow()
                .withSchedule(simpleSchedule()
                        .withIntervalInSeconds(10)
                        .repeatForever())
                .build();
```



#### 3、将任务和触发器注册到调度器中

```java
sched.scheduleJob(job, trigger);
```



#### 4、启动调度器

```java
sched.start();
```

