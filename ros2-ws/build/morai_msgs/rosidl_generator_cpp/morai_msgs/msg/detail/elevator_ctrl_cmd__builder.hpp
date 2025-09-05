// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from morai_msgs:msg/ElevatorCtrlCmd.idl
// generated code does not contain a copyright notice

#ifndef MORAI_MSGS__MSG__DETAIL__ELEVATOR_CTRL_CMD__BUILDER_HPP_
#define MORAI_MSGS__MSG__DETAIL__ELEVATOR_CTRL_CMD__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "morai_msgs/msg/detail/elevator_ctrl_cmd__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace morai_msgs
{

namespace msg
{

namespace builder
{

class Init_ElevatorCtrlCmd_target_velocity
{
public:
  explicit Init_ElevatorCtrlCmd_target_velocity(::morai_msgs::msg::ElevatorCtrlCmd & msg)
  : msg_(msg)
  {}
  ::morai_msgs::msg::ElevatorCtrlCmd target_velocity(::morai_msgs::msg::ElevatorCtrlCmd::_target_velocity_type arg)
  {
    msg_.target_velocity = std::move(arg);
    return std::move(msg_);
  }

private:
  ::morai_msgs::msg::ElevatorCtrlCmd msg_;
};

class Init_ElevatorCtrlCmd_arrival_acceleration
{
public:
  explicit Init_ElevatorCtrlCmd_arrival_acceleration(::morai_msgs::msg::ElevatorCtrlCmd & msg)
  : msg_(msg)
  {}
  Init_ElevatorCtrlCmd_target_velocity arrival_acceleration(::morai_msgs::msg::ElevatorCtrlCmd::_arrival_acceleration_type arg)
  {
    msg_.arrival_acceleration = std::move(arg);
    return Init_ElevatorCtrlCmd_target_velocity(msg_);
  }

private:
  ::morai_msgs::msg::ElevatorCtrlCmd msg_;
};

class Init_ElevatorCtrlCmd_departure_acceleration
{
public:
  explicit Init_ElevatorCtrlCmd_departure_acceleration(::morai_msgs::msg::ElevatorCtrlCmd & msg)
  : msg_(msg)
  {}
  Init_ElevatorCtrlCmd_arrival_acceleration departure_acceleration(::morai_msgs::msg::ElevatorCtrlCmd::_departure_acceleration_type arg)
  {
    msg_.departure_acceleration = std::move(arg);
    return Init_ElevatorCtrlCmd_arrival_acceleration(msg_);
  }

private:
  ::morai_msgs::msg::ElevatorCtrlCmd msg_;
};

class Init_ElevatorCtrlCmd_target_floor
{
public:
  explicit Init_ElevatorCtrlCmd_target_floor(::morai_msgs::msg::ElevatorCtrlCmd & msg)
  : msg_(msg)
  {}
  Init_ElevatorCtrlCmd_departure_acceleration target_floor(::morai_msgs::msg::ElevatorCtrlCmd::_target_floor_type arg)
  {
    msg_.target_floor = std::move(arg);
    return Init_ElevatorCtrlCmd_departure_acceleration(msg_);
  }

private:
  ::morai_msgs::msg::ElevatorCtrlCmd msg_;
};

class Init_ElevatorCtrlCmd_source_floor
{
public:
  explicit Init_ElevatorCtrlCmd_source_floor(::morai_msgs::msg::ElevatorCtrlCmd & msg)
  : msg_(msg)
  {}
  Init_ElevatorCtrlCmd_target_floor source_floor(::morai_msgs::msg::ElevatorCtrlCmd::_source_floor_type arg)
  {
    msg_.source_floor = std::move(arg);
    return Init_ElevatorCtrlCmd_target_floor(msg_);
  }

private:
  ::morai_msgs::msg::ElevatorCtrlCmd msg_;
};

class Init_ElevatorCtrlCmd_target_floor_control_signal
{
public:
  explicit Init_ElevatorCtrlCmd_target_floor_control_signal(::morai_msgs::msg::ElevatorCtrlCmd & msg)
  : msg_(msg)
  {}
  Init_ElevatorCtrlCmd_source_floor target_floor_control_signal(::morai_msgs::msg::ElevatorCtrlCmd::_target_floor_control_signal_type arg)
  {
    msg_.target_floor_control_signal = std::move(arg);
    return Init_ElevatorCtrlCmd_source_floor(msg_);
  }

private:
  ::morai_msgs::msg::ElevatorCtrlCmd msg_;
};

class Init_ElevatorCtrlCmd_source_floor_control_signal
{
public:
  explicit Init_ElevatorCtrlCmd_source_floor_control_signal(::morai_msgs::msg::ElevatorCtrlCmd & msg)
  : msg_(msg)
  {}
  Init_ElevatorCtrlCmd_target_floor_control_signal source_floor_control_signal(::morai_msgs::msg::ElevatorCtrlCmd::_source_floor_control_signal_type arg)
  {
    msg_.source_floor_control_signal = std::move(arg);
    return Init_ElevatorCtrlCmd_target_floor_control_signal(msg_);
  }

private:
  ::morai_msgs::msg::ElevatorCtrlCmd msg_;
};

class Init_ElevatorCtrlCmd_door_close_signal
{
public:
  explicit Init_ElevatorCtrlCmd_door_close_signal(::morai_msgs::msg::ElevatorCtrlCmd & msg)
  : msg_(msg)
  {}
  Init_ElevatorCtrlCmd_source_floor_control_signal door_close_signal(::morai_msgs::msg::ElevatorCtrlCmd::_door_close_signal_type arg)
  {
    msg_.door_close_signal = std::move(arg);
    return Init_ElevatorCtrlCmd_source_floor_control_signal(msg_);
  }

private:
  ::morai_msgs::msg::ElevatorCtrlCmd msg_;
};

class Init_ElevatorCtrlCmd_door_open_signal
{
public:
  explicit Init_ElevatorCtrlCmd_door_open_signal(::morai_msgs::msg::ElevatorCtrlCmd & msg)
  : msg_(msg)
  {}
  Init_ElevatorCtrlCmd_door_close_signal door_open_signal(::morai_msgs::msg::ElevatorCtrlCmd::_door_open_signal_type arg)
  {
    msg_.door_open_signal = std::move(arg);
    return Init_ElevatorCtrlCmd_door_close_signal(msg_);
  }

private:
  ::morai_msgs::msg::ElevatorCtrlCmd msg_;
};

class Init_ElevatorCtrlCmd_ev_id
{
public:
  explicit Init_ElevatorCtrlCmd_ev_id(::morai_msgs::msg::ElevatorCtrlCmd & msg)
  : msg_(msg)
  {}
  Init_ElevatorCtrlCmd_door_open_signal ev_id(::morai_msgs::msg::ElevatorCtrlCmd::_ev_id_type arg)
  {
    msg_.ev_id = std::move(arg);
    return Init_ElevatorCtrlCmd_door_open_signal(msg_);
  }

private:
  ::morai_msgs::msg::ElevatorCtrlCmd msg_;
};

class Init_ElevatorCtrlCmd_header
{
public:
  Init_ElevatorCtrlCmd_header()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ElevatorCtrlCmd_ev_id header(::morai_msgs::msg::ElevatorCtrlCmd::_header_type arg)
  {
    msg_.header = std::move(arg);
    return Init_ElevatorCtrlCmd_ev_id(msg_);
  }

private:
  ::morai_msgs::msg::ElevatorCtrlCmd msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::morai_msgs::msg::ElevatorCtrlCmd>()
{
  return morai_msgs::msg::builder::Init_ElevatorCtrlCmd_header();
}

}  // namespace morai_msgs

#endif  // MORAI_MSGS__MSG__DETAIL__ELEVATOR_CTRL_CMD__BUILDER_HPP_
