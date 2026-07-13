package com.example.login;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import com.fasterxml.jackson.databind.ObjectMapper;

import java.io.IOException;
import java.io.PrintWriter;

/**
 * 注册接口 Servlet
 * 访问路径: /register
 */
@WebServlet("/register")
public class RegisterServlet extends HttpServlet {
    
    private LoginService loginService = new LoginService();
    private ObjectMapper objectMapper = new ObjectMapper();
    
    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response) 
            throws ServletException, IOException {
        
        // 设置请求和响应编码
        request.setCharacterEncoding("UTF-8");
        response.setContentType("application/json;charset=UTF-8");
        
        // 获取请求参数
        String username = request.getParameter("username");
        String password = request.getParameter("password");
        
        // 执行注册
        LoginResult result = loginService.register(username, password);
        
        // 返回JSON响应
        PrintWriter out = response.getWriter();
        String jsonResponse = objectMapper.writeValueAsString(result);
        out.print(jsonResponse);
        out.flush();
    }
    
    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response) 
            throws ServletException, IOException {
        // GET请求返回错误信息
        response.setContentType("application/json;charset=UTF-8");
        PrintWriter out = response.getWriter();
        LoginResult result = new LoginResult(false, "请使用POST方法访问注册接口");
        out.print(objectMapper.writeValueAsString(result));
        out.flush();
    }
}