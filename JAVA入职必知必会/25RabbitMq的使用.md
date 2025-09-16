# RabbitMq的使用

## 引言

RabbitMQ作为一款开源的消息代理和队列服务器，在企业级应用中广泛用于实现系统解耦、异步通信和流量削峰。对于刚入职的Java开发者来说，掌握RabbitMQ的基本使用是处理分布式系统通信的必备技能。本文将全面介绍如何在Spring Boot项目中集成和使用RabbitMQ。

## 一、RabbitMQ快速集成

### 1. 添加依赖

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-amqp</artifactId>
</dependency>
<!-- 使用JSON序列化 -->
<dependency>
    <groupId>com.fasterxml.jackson.dataformat</groupId>
    <artifactId>jackson-dataformat-xml</artifactId>
</dependency>
```

### 2. 配置连接信息

#### 生产者配置
```yaml
spring:
  rabbitmq:
    host: 110.40.209.16
    port: 5672
    username: longweixu
    password: lwx521
    virtual-host: /
```

#### 消费者配置
```yaml
spring:
  rabbitmq:
    host: 110.40.209.16
    port: 5672
    username: longweixu
    password: lwx521
    virtual-host: /
    listener:
      simple:
        prefetch: 1  # 每次只处理一个消息，处理完才获取下一个
```

## 二、核心配置详解

### 1. 消息序列化配置

```java
@SpringBootApplication
@EnableRabbit  // 开启RabbitMQ支持
public class ConsumerApp {
    public static void main(String[] args) {
        SpringApplication.run(ConsumerApp.class, args);
    }

    // 配置JSON消息转换器
    @Bean
    public MessageConverter jacksonMessageConvertor() {
        Jackson2JsonMessageConverter converter = new Jackson2JsonMessageConverter();
        converter.setCreateMessageIds(true);  // 开启消息ID自动生成
        return converter;
    }
}
```

**为什么使用JSON序列化？**
- 可读性好
- 跨语言支持
- 比JDK序列化更高效
- 避免安全漏洞

## 三、生产者实战

### 1. 声明交换机、队列和绑定关系

```java
@Configuration
public class RabbitMqConfig {
    
    private static final String EXCHANGE_NAME = "amq.topic";
    private static final String QUEUE_NAME = "alarm.data.topic.queue";
    private static final String CONFIRM_QUEUE_NAME = "alarm.confirm.data.topic.queue";
    
    // 声明Topic交换机
    @Bean
    public TopicExchange exchange() {
        return new TopicExchange(EXCHANGE_NAME, true, false);
    }
    
    // 声明告警队列
    @Bean("alarmQueue")
    public Queue alarmQueue() {
        return new Queue(QUEUE_NAME, true, false, false);
    }
    
    // 声明确认队列
    @Bean("confirmAlarmQueue")
    public Queue confirmAlarmQueue() {
        return new Queue(CONFIRM_QUEUE_NAME, true, false, false);
    }
    
    // 绑定告警队列
    @Bean
    public Binding alarmBinding(@Qualifier("alarmQueue") Queue queue, 
                              TopicExchange exchange) {
        return BindingBuilder.bind(queue)
               .to(exchange)
               .with("server.event.#");
    }
    
    // 绑确认队列
    @Bean
    public Binding confirmAlarmBinding(@Qualifier("confirmAlarmQueue") Queue queue,
                                     TopicExchange exchange) {
        return BindingBuilder.bind(queue)
               .to(exchange)
               .with("server.event_confirm.#");
    }
}
```

### 2. 发送消息

```java
@Service
public class AlarmProducer {
    
    @Autowired
    private RabbitTemplate rabbitTemplate;
    
    private static final String EXCHANGE_NAME = "amq.topic";
    
    // 发送告警消息
    public void sendAlarmMessage(String message) {
        rabbitTemplate.convertAndSend(EXCHANGE_NAME, "server.event.#", message);
        log.info("告警消息发送成功: {}", message);
    }
    
    // 发送确认消息
    public void sendConfirmMessage(String message) {
        rabbitTemplate.convertAndSend(EXCHANGE_NAME, "server.event_confirm.#", message);
        log.info("确认消息发送成功: {}", message);
    }
}
```

## 四、消费者实战

### 1. 消息监听处理

```java
@Component
public class AlarmConsumer {
    
    @Autowired
    private IAlarmService alarmService;
    
    // 监听告警队列，5个并发消费者
    @RabbitListener(queues = "alarm.data.topic.queue", concurrency = "5")
    public void processAlarm(String data) {
        alarmService.dealAlarmData(data);
    }
    
    // 监听确认队列，5个并发消费者
    @RabbitListener(queues = "alarm.confirm.data.topic.queue", concurrency = "5")
    public void processConfirmAlarm(String data) {
        alarmService.dealConfirmAlarmData(data);
    }
}
```

### 2. 业务处理实现

```java
@Service
@Transactional
public class AlarmServiceImpl implements IAlarmService {
    
    @Autowired
    private DceEquipAlarmMapper alarmMapper;
    
    @Override
    public void dealAlarmData(String data) {
        try {
            EquipAlarmResp alarmResp = JSON.parseObject(data, EquipAlarmResp.class);
            DceEquipAlarmDto alarmDto = convertToDto(alarmResp);
            
            // 检查是否已存在
            boolean exists = alarmMapper.existsById(alarmDto.getAlarmId());
            
            if (exists) {
                alarmMapper.updateBatch(Collections.singletonList(alarmDto));
            } else {
                alarmMapper.insertBatch(Collections.singletonList(alarmDto));
            }
        } catch (Exception e) {
            log.error("处理告警数据异常", e);
            throw new RuntimeException("处理告警数据失败", e);
        }
    }
    
    @Override
    public void dealConfirmAlarmData(String data) {
        try {
            EquipConfirmAlarmResp confirmResp = JSON.parseObject(data, EquipConfirmAlarmResp.class);
            confirmResp.setConfirmTime(System.currentTimeMillis() / 1000);
            alarmMapper.updateConfirmAlarmBatch(confirmResp, confirmResp.getAlarmIds());
        } catch (Exception e) {
            log.error("处理确认告警异常", e);
            throw new RuntimeException("处理确认告警失败", e);
        }
    }
    
    private DceEquipAlarmDto convertToDto(EquipAlarmResp resp) {
        DceEquipAlarmDto dto = new DceEquipAlarmDto();
        // 属性拷贝...
        dto.setCreateTime(new Date());
        dto.setAlarmTime(resp.getAlarmTime() / 1000);
        return dto;
    }
}
```

## 五、RabbitMQ核心概念

### 1. 消息确认机制
- **生产者确认**：确保消息到达Broker
- **消费者确认**：确保消息被正确处理

### 2. 交换机类型
- **Direct**：精确匹配RoutingKey
- **Topic**：模糊匹配RoutingKey
- **Fanout**：广播到所有队列
- **Headers**：通过消息头匹配

### 3. 队列属性
- **持久化**：重启后队列不丢失
- **排他性**：仅对声明它的连接可见
- **自动删除**：当最后一个消费者取消订阅时删除

## 六、最佳实践

1. **消息序列化**：
   - 使用JSON代替JDK序列化
   - 保持消息结构简单

2. **错误处理**：
   - 实现重试机制
   - 记录死信队列
   - 监控未确认消息

3. **性能优化**：
   - 合理设置预取值(prefetch)
   - 使用批量操作
   - 适当增加消费者并发数

4. **事务管理**：
   - 保持消息发送与业务操作的事务一致性
   - 考虑使用补偿机制

5. **监控告警**：
   - 监控队列积压情况
   - 设置消费者处理超时告警

## 七、常见问题解决方案

1. **消息丢失**：
   - 启用生产者确认模式
   - 使用持久化队列和消息
   - 正确处理消费者确认

2. **消息重复**：
   - 实现消费幂等性
   - 使用唯一消息ID

3. **消息积压**：
   - 增加消费者实例
   - 优化消费逻辑性能
   - 设置合理的TTL

4. **顺序问题**：
   - 单个队列单消费者保证顺序
   - 业务层面处理顺序要求

## 结语

RabbitMQ作为企业级消息中间件，掌握其核心使用方法是Java开发者必备技能。本文从基础配置到生产消费实践，为你提供了全面的入门指南。实际开发中，建议根据业务场景选择合适的交换机类型、确认机制和错误处理策略，构建稳定可靠的消息系统。

记住：良好的消息设计和完善的监控是保证RabbitMQ稳定运行的关键！