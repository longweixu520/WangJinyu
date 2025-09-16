# kafka的使用

## 引言

Kafka作为分布式流处理平台，在现代分布式系统中扮演着重要角色。对于刚入职的Java开发者来说，掌握Kafka的基本使用是处理异步消息、构建解耦系统的必备技能。本文将带你从零开始，了解如何在Spring Boot项目中集成和使用Kafka。

## 一、Kafka初体验：快速集成

### 1. 添加Kafka依赖

在Spring Boot项目中，集成Kafka非常简单：

```xml
<dependency>
    <groupId>org.springframework.kafka</groupId>
    <artifactId>spring-kafka</artifactId>
</dependency>
```

或者使用Spring Cloud Stream的方式：

```xml
<dependency>
    <groupId>org.springframework.cloud</groupId>
    <artifactId>spring-cloud-starter-stream-kafka</artifactId>
</dependency>
```

### 2. 配置Kafka连接

在`application.yml`中配置Kafka：

```yaml
spring:
  kafka:
    bootstrap-servers: 156.65.20.76:9092,156.65.20.77:9092,156.65.20.78:9092
    listener:
      ack-mode: manual_immediate  # 手动立即确认
      concurrency: 3             # 消费者并发数
      missing-topics-fatal: false # 主题不存在不报错
    producer:
      key-serializer: org.apache.kafka.common.serialization.StringSerializer
      value-serializer: org.apache.kafka.common.serialization.StringSerializer
      acks: 1  # 平衡可靠性和吞吐量的设置
    consumer:
      auto-offset-reset: earliest  # 从最早的消息开始消费
      enable-auto-commit: false    # 禁用自动提交偏移量
      key-deserializer: org.apache.kafka.common.serialization.StringDeserializer
      value-deserializer: org.apache.kafka.common.serialization.StringDeserializer
```

## 二、Kafka主题管理

### 1. 自动创建主题（不推荐）

修改Kafka配置文件`server.properties`：

```
num.partitions=3
auto.create.topics.enable=true
default.replication.factor=3
```

### 2. 手动创建主题（推荐）

```bash
./kafka-topics.sh --create \
--bootstrap-server localhost:9092 \
--replication-factor 3 \
--partitions 3 \
--topic zhuoye
```

## 三、生产者实战

```java
@Slf4j
@Component
public class MetricProducer {
    
    @Autowired
    private KafkaTemplate<String, String> kafkaTemplate;
    
    @Autowired
    private ExecutorService executorService;
    
    private static final String TOPIC_NAME = "zhuoye";
    
    public void sendMetricData() {
        List<Message> messages = Collections.synchronizedList(new ArrayList<>());
        boolean successFlag = true;
        
        // 获取查询时间范围
        long startTime = getLastQueryTime();
        long endTime = System.currentTimeMillis();
        
        try {
            List<CloudInstanceAssetDto> instances = queryRunningInstances();
            if (CollectionUtils.isEmpty(instances)) {
                return;
            }
            
            // 使用CountDownLatch等待所有线程完成
            CountDownLatch latch = new CountDownLatch(instances.size());
            
            instances.forEach(instance -> executorService.submit(() -> {
                try {
                    processInstanceMetrics(instance, startTime, endTime, messages);
                } catch (Exception e) {
                    log.error("处理实例指标异常", e);
                } finally {
                    latch.countDown();
                }
            }));
            
            latch.await();
            
            // 过滤并发送有效消息
            messages.stream()
                .filter(msg -> StringUtils.isNotBlank(msg.getValue()))
                .filter(msg -> !"noSuchInstance".equals(msg.getValue()))
                .forEach(msg -> kafkaTemplate.send(TOPIC_NAME, msg));
                
        } catch (Exception e) {
            successFlag = false;
            log.error("发送指标数据失败", e);
        }
        
        // 更新查询时间记录
        if (successFlag) {
            updateQueryTimeRecord(endTime);
        }
    }
    
    // 其他辅助方法...
}
```

**生产者的关键点：**
1. 使用线程池提高处理效率
2. 使用`CountDownLatch`确保所有线程完成
3. 对消息进行过滤处理
4. 使用`KafkaTemplate`发送消息

## 四、消费者实战

```java
@Slf4j
@Component
public class MetricConsumer {

    @KafkaListener(topics = "zhuoye", groupId = "zhuoye-aliyunmetric")
    public void consumeMetricMessage(ConsumerRecord<String, String> record, 
                                   Acknowledgment ack) {
        try {
            String metricData = record.value();
            // 处理数据并存储
            processAndStoreMetric(metricData);
            
            // 手动提交偏移量
            ack.acknowledge();
        } catch (Exception e) {
            log.error("消费阿里云指标消息失败 [topic: zhuoye]", e);
            // 可根据业务需求决定是否重试
        }
    }
    
    private void processAndStoreMetric(String data) {
        // 具体的业务处理逻辑
    }
}
```

**消费者的关键点：**
1. 使用`@KafkaListener`注解定义消费者
2. 手动提交偏移量确保消息不丢失
3. 完善的异常处理
4. 记录详细的日志

## 五、Kafka常用运维命令

```bash
# 创建主题
./kafka-topics.sh --create --bootstrap-server localhost:9092 \
--replication-factor 3 --partitions 3 --topic zhuoye

# 实时消费消息
./kafka-console-consumer.sh --bootstrap-server localhost:9093 --topic zhuoye

# 修改分区数
./kafka-topics.sh --alter --bootstrap-server localhost:9092 \
--partitions 6 --topic zhuoye

# 查看主题详情
./kafka-topics.sh --describe --bootstrap-server localhost:9092 --topic zhuoye

# 查看消费者组情况
./kafka-consumer-groups.sh --bootstrap-server localhost:9092 \
--group zhuoye-aliyunmetric --describe
```

## 六、Kafka最佳实践

1. **分区设计**：
   - 根据吞吐量需求设置合理分区数
   - 分区数一般设置为消费者数量的整数倍

2. **消息可靠性**：
   - 生产端：根据业务需求设置`acks`(0,1,-1/all)
   - 消费端：使用手动提交偏移量

3. **性能优化**：
   - 批量发送消息
   - 适当增加`linger.ms`和`batch.size`
   - 合理设置消费者并发数

4. **监控与告警**：
   - 监控消费者滞后(lag)情况
   - 设置分区不均衡告警

5. **消息设计**：
   - 保持消息大小合理(建议1KB以内)
   - 使用Schema注册中心管理消息格式

## 七、常见问题解决方案

1. **消息重复消费**：
   - 实现消费逻辑的幂等性
   - 使用事务消息

2. **消息顺序问题**：
   - 确保同一业务键的消息发送到同一分区
   - 单分区单消费者保证严格顺序

3. **消费滞后**：
   - 增加消费者实例
   - 优化消费逻辑性能
   - 调整`max.poll.records`减少单次拉取量

## 结语

Kafka作为分布式消息系统的核心组件，掌握其基本使用是Java开发者的必备技能。本文从集成配置、生产消费到运维命令，为你提供了全面的入门指南。实际开发中，建议结合具体业务场景，灵活运用Kafka的各种特性，构建高效可靠的消息系统。

记住：良好的监控和合理的容量规划是保证Kafka稳定运行的关键！