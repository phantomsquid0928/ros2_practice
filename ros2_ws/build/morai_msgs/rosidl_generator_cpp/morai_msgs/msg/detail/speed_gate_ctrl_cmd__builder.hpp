// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from morai_msgs:msg/SpeedGateCtrlCmd.idl
// generated code does not contain a copyright notice

#ifndef MORAI_MSGS__MSG__DETAIL__SPEED_GATE_CTRL_CMD__BUILDER_HPP_
#define MORAI_MSGS__MSG__DETAIL__SPEED_GATE_CTRL_CMD__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "morai_msgs/msg/detail/speed_gate_ctrl_cmd__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace morai_msgs
{

namespace msg
{

namespace builder
{

class Init_SpeedGateCtrlCmd_close_signal
{
public:
  explicit Init_SpeedGateCtrlCmd_close_signal(::morai_msgs::msg::SpeedGateCtrlCmd & msg)
  : msg_(msg)
  {}
  ::morai_msgs::msg::SpeedGateCtrlCmd close_signal(::morai_msgs::msg::SpeedGateCtrlCmd::_close_signal_type arg)
  {
    msg_.close_signal = std::move(arg);
    return std::move(msg_);
  }

private:
  ::morai_msgs::msg::SpeedGateCtrlCmd msg_;
};

class Init_SpeedGateCtrlCmd_open_signal
{
public:
  explicit Init_SpeedGateCtrlCmd_open_signal(::morai_msgs::msg::SpeedGateCtrlCmd & msg)
  : msg_(msg)
  {}
  Init_SpeedGateCtrlCmd_close_signal open_signal(::morai_msgs::msg::SpeedGateCtrlCmd::_open_signal_type arg)
  {
    msg_.open_signal = std::move(arg);
    return Init_SpeedGateCtrlCmd_close_signal(msg_);
  }

private:
  ::morai_msgs::msg::SpeedGateCtrlCmd msg_;
};

class Init_SpeedGateCtrlCmd_id
{
public:
  explicit Init_SpeedGateCtrlCmd_id(::morai_msgs::msg::SpeedGateCtrlCmd & msg)
  : msg_(msg)
  {}
  Init_SpeedGateCtrlCmd_open_signal id(::morai_msgs::msg::SpeedGateCtrlCmd::_id_type arg)
  {
    msg_.id = std::move(arg);
    return Init_SpeedGateCtrlCmd_open_signal(msg_);
  }

private:
  ::morai_msgs::msg::SpeedGateCtrlCmd msg_;
};

class Init_SpeedGateCtrlCmd_header
{
public:
  Init_SpeedGateCtrlCmd_header()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_SpeedGateCtrlCmd_id header(::morai_msgs::msg::SpeedGateCtrlCmd::_header_type arg)
  {
    msg_.header = std::move(arg);
    return Init_SpeedGateCtrlCmd_id(msg_);
  }

private:
  ::morai_msgs::msg::SpeedGateCtrlCmd msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::morai_msgs::msg::SpeedGateCtrlCmd>()
{
  return morai_msgs::msg::builder::Init_SpeedGateCtrlCmd_header();
}

}  // namespace morai_msgs

#endif  // MORAI_MSGS__MSG__DETAIL__SPEED_GATE_CTRL_CMD__BUILDER_HPP_
