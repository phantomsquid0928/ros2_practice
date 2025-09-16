// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from morai_msgs:msg/AutoDoorCtrlCmd.idl
// generated code does not contain a copyright notice

#ifndef MORAI_MSGS__MSG__DETAIL__AUTO_DOOR_CTRL_CMD__BUILDER_HPP_
#define MORAI_MSGS__MSG__DETAIL__AUTO_DOOR_CTRL_CMD__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "morai_msgs/msg/detail/auto_door_ctrl_cmd__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace morai_msgs
{

namespace msg
{

namespace builder
{

class Init_AutoDoorCtrlCmd_close_signal
{
public:
  explicit Init_AutoDoorCtrlCmd_close_signal(::morai_msgs::msg::AutoDoorCtrlCmd & msg)
  : msg_(msg)
  {}
  ::morai_msgs::msg::AutoDoorCtrlCmd close_signal(::morai_msgs::msg::AutoDoorCtrlCmd::_close_signal_type arg)
  {
    msg_.close_signal = std::move(arg);
    return std::move(msg_);
  }

private:
  ::morai_msgs::msg::AutoDoorCtrlCmd msg_;
};

class Init_AutoDoorCtrlCmd_open_signal
{
public:
  explicit Init_AutoDoorCtrlCmd_open_signal(::morai_msgs::msg::AutoDoorCtrlCmd & msg)
  : msg_(msg)
  {}
  Init_AutoDoorCtrlCmd_close_signal open_signal(::morai_msgs::msg::AutoDoorCtrlCmd::_open_signal_type arg)
  {
    msg_.open_signal = std::move(arg);
    return Init_AutoDoorCtrlCmd_close_signal(msg_);
  }

private:
  ::morai_msgs::msg::AutoDoorCtrlCmd msg_;
};

class Init_AutoDoorCtrlCmd_id
{
public:
  explicit Init_AutoDoorCtrlCmd_id(::morai_msgs::msg::AutoDoorCtrlCmd & msg)
  : msg_(msg)
  {}
  Init_AutoDoorCtrlCmd_open_signal id(::morai_msgs::msg::AutoDoorCtrlCmd::_id_type arg)
  {
    msg_.id = std::move(arg);
    return Init_AutoDoorCtrlCmd_open_signal(msg_);
  }

private:
  ::morai_msgs::msg::AutoDoorCtrlCmd msg_;
};

class Init_AutoDoorCtrlCmd_header
{
public:
  Init_AutoDoorCtrlCmd_header()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_AutoDoorCtrlCmd_id header(::morai_msgs::msg::AutoDoorCtrlCmd::_header_type arg)
  {
    msg_.header = std::move(arg);
    return Init_AutoDoorCtrlCmd_id(msg_);
  }

private:
  ::morai_msgs::msg::AutoDoorCtrlCmd msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::morai_msgs::msg::AutoDoorCtrlCmd>()
{
  return morai_msgs::msg::builder::Init_AutoDoorCtrlCmd_header();
}

}  // namespace morai_msgs

#endif  // MORAI_MSGS__MSG__DETAIL__AUTO_DOOR_CTRL_CMD__BUILDER_HPP_
