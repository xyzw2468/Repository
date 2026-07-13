package com.example.login;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/**
 * 登录服务类
 */
public class LoginService {
    
    // 模拟数据库存储的用户信息
    private static final Map<String, String> USER_DATABASE = new HashMap<>();
    
    static {
        // 初始化一些测试用户
        USER_DATABASE.put("admin", "admin123");
        USER_DATABASE.put("user", "user123");
        USER_DATABASE.put("test", "test123");
    }
    
    /**
     * 用户登录
     * @param username 用户名
     * @param password 密码
     * @return 登录结果
     */
    public LoginResult login(String username, String password) {
        // 参数校验
        if (username == null || username.trim().isEmpty()) {
            return new LoginResult(false, "用户名不能为空");
        }
        
        if (password == null || password.trim().isEmpty()) {
            return new LoginResult(false, "密码不能为空");
        }
        
        // 验证用户名和密码
        String storedPassword = USER_DATABASE.get(username);
        if (storedPassword == null) {
            return new LoginResult(false, "用户不存在");
        }
        
        if (!storedPassword.equals(password)) {
            return new LoginResult(false, "密码错误");
        }
        
        // 登录成功,生成token
        String token = UUID.randomUUID().toString();
        return new LoginResult(true, "登录成功", token);
    }
    
    /**
     * 用户注册
     * @param username 用户名
     * @param password 密码
     * @return 注册结果
     */
    public LoginResult register(String username, String password) {
        // 参数校验
        if (username == null || username.trim().isEmpty()) {
            return new LoginResult(false, "用户名不能为空");
        }
        
        if (password == null || password.trim().isEmpty()) {
            return new LoginResult(false, "密码不能为空");
        }
        
        // 检查用户是否已存在
        if (USER_DATABASE.containsKey(username)) {
            return new LoginResult(false, "用户名已存在");
        }
        
        // 添加用户
        USER_DATABASE.put(username, password);
        return new LoginResult(true, "注册成功");
    }
}