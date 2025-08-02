#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
用户管理脚本
用于添加、删除和修改用户账户
"""

import json
import hashlib
import os
import sys

CONFIG_FILE = 'config.json'

def load_config():
    """加载配置文件"""
    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"配置文件 {CONFIG_FILE} 不存在，将创建新文件")
        return {"users": {}, "esp_url": "http://192.168.10.21:25555"}

def save_config(config):
    """保存配置文件"""
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=4, ensure_ascii=False)
    print(f"配置已保存到 {CONFIG_FILE}")

def hash_password(password):
    """对密码进行SHA256哈希"""
    return hashlib.sha256(password.encode()).hexdigest()

def add_user(username, password, name=None):
    """添加新用户"""
    config = load_config()
    
    if username in config['users']:
        print(f"用户 '{username}' 已存在！")
        return False
    
    config['users'][username] = {
        'password': hash_password(password),
        'name': name or username
    }
    
    save_config(config)
    print(f"用户 '{username}' 添加成功！")
    return True

def delete_user(username):
    """删除用户"""
    config = load_config()
    
    if username not in config['users']:
        print(f"用户 '{username}' 不存在！")
        return False
    
    del config['users'][username]
    save_config(config)
    print(f"用户 '{username}' 删除成功！")
    return True

def change_password(username, new_password):
    """修改用户密码"""
    config = load_config()
    
    if username not in config['users']:
        print(f"用户 '{username}' 不存在！")
        return False
    
    config['users'][username]['password'] = hash_password(new_password)
    save_config(config)
    print(f"用户 '{username}' 密码修改成功！")
    return True

def list_users():
    """列出所有用户"""
    config = load_config()
    
    if not config['users']:
        print("没有用户")
        return
    
    print("\n当前用户列表:")
    print("-" * 50)
    for username, user_info in config['users'].items():
        print(f"用户名: {username}")
        print(f"显示名: {user_info['name']}")
        print("-" * 50)

def interactive_mode():
    """交互模式"""
    while True:
        print("\n=== 用户管理系统 ===")
        print("1. 添加用户")
        print("2. 删除用户")
        print("3. 修改密码")
        print("4. 查看用户列表")
        print("5. 退出")
        
        choice = input("\n请选择操作 (1-5): ").strip()
        
        if choice == '1':
            username = input("请输入用户名: ").strip()
            password = input("请输入密码: ").strip()
            name = input("请输入显示名 (可选): ").strip()
            if username and password:
                add_user(username, password, name if name else None)
            else:
                print("用户名和密码不能为空！")
                
        elif choice == '2':
            username = input("请输入要删除的用户名: ").strip()
            if username:
                confirm = input(f"确定要删除用户 '{username}' 吗？(y/N): ").strip().lower()
                if confirm == 'y':
                    delete_user(username)
            else:
                print("用户名不能为空！")
                
        elif choice == '3':
            username = input("请输入用户名: ").strip()
            new_password = input("请输入新密码: ").strip()
            if username and new_password:
                change_password(username, new_password)
            else:
                print("用户名和新密码不能为空！")
                
        elif choice == '4':
            list_users()
            
        elif choice == '5':
            print("退出用户管理系统")
            break
            
        else:
            print("无效选择，请重新输入！")

def main():
    """主函数"""
    if len(sys.argv) == 1:
        # 无参数时进入交互模式
        interactive_mode()
        return
    
    command = sys.argv[1]
    
    if command == 'add' and len(sys.argv) >= 4:
        username = sys.argv[2]
        password = sys.argv[3]
        name = sys.argv[4] if len(sys.argv) > 4 else None
        add_user(username, password, name)
        
    elif command == 'delete' and len(sys.argv) >= 3:
        username = sys.argv[2]
        delete_user(username)
        
    elif command == 'password' and len(sys.argv) >= 4:
        username = sys.argv[2]
        new_password = sys.argv[3]
        change_password(username, new_password)
        
    elif command == 'list':
        list_users()
        
    else:
        print("用法:")
        print("  python user_manager.py                    # 交互模式")
        print("  python user_manager.py add <用户名> <密码> [显示名]")
        print("  python user_manager.py delete <用户名>")
        print("  python user_manager.py password <用户名> <新密码>")
        print("  python user_manager.py list")

if __name__ == '__main__':
    main() 