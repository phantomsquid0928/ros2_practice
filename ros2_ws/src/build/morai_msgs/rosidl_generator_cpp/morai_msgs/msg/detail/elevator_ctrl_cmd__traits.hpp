// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from morai_msgs:msg/ElevatorCtrlCmd.idl
// generated code does not contain a copyright notice

#ifndef MORAI_MSGS__MSG__DETAIL__ELEVATOR_CTRL_CMD__TRAITS_HPP_
#define MORAI_MSGS__MSG__DETAIL__ELEVATOR_CTRL_CMD__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "morai_msgs/msg/detail/elevator_ctrl_cmd__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

// Include directives for member types
// Member 'header'
#include "std_msgs/msg/detail/header__traits.hpp"

namespace morai_msgs
{

namespace msg
{

inline void to_flow_style_yaml(
  const ElevatorCtrlCmd & msg,
  std::ostream & out)
{
  out << "{";
  // member: header
  {
    out << "header: ";
    to_flow_style_yaml(msg.header, out);
    out << ", ";
  }

  // member: ev_id
  {
    out << "ev_id: ";
    rosidl_generator_traits::value_to_yaml(msg.ev_id, out);
    out << ", ";
  }

  // member: door_open_signal
  {
    out << "door_open_signal: ";
    rosidl_generator_traits::value_to_yaml(msg.door_open_signal, out);
    out << ", ";
  }

  // member: door_close_signal
  {
    out << "door_close_signal: ";
    rosidl_generator_traits::value_to_yaml(msg.door_close_signal, out);
    out << ", ";
  }

  // member: source_floor_control_signal
  {
    out << "source_floor_control_signal: ";
    rosidl_generator_traits::value_to_yaml(msg.source_floor_control_signal, out);
    out << ", ";
  }

  // member: target_floor_control_signal
  {
    out << "target_floor_control_signal: ";
    rosidl_generator_traits::value_to_yaml(msg.target_floor_control_signal, out);
    out << ", ";
  }

  // member: source_floor
  {
    out << "source_floor: ";
    rosidl_generator_traits::value_to_yaml(msg.source_floor, out);
    out << ", ";
  }

  // member: target_floor
  {
    out << "target_floor: ";
    rosidl_generator_traits::value_to_yaml(msg.target_floor, out);
    out << ", ";
  }

  // member: departure_acceleration
  {
    out << "departure_acceleration: ";
    rosidl_generator_traits::value_to_yaml(msg.departure_acceleration, out);
    out << ", ";
  }

  // member: arrival_acceleration
  {
    out << "arrival_acceleration: ";
    rosidl_generator_traits::value_to_yaml(msg.arrival_acceleration, out);
    out << ", ";
  }

  // member: target_velocity
  {
    out << "target_velocity: ";
    rosidl_generator_traits::value_to_yaml(msg.target_velocity, out);
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const ElevatorCtrlCmd & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: header
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "header:\n";
    to_block_style_yaml(msg.header, out, indentation + 2);
  }

  // member: ev_id
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "ev_id: ";
    rosidl_generator_traits::value_to_yaml(msg.ev_id, out);
    out << "\n";
  }

  // member: door_open_signal
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "door_open_signal: ";
    rosidl_generator_traits::value_to_yaml(msg.door_open_signal, out);
    out << "\n";
  }

  // member: door_close_signal
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "door_close_signal: ";
    rosidl_generator_traits::value_to_yaml(msg.door_close_signal, out);
    out << "\n";
  }

  // member: source_floor_control_signal
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "source_floor_control_signal: ";
    rosidl_generator_traits::value_to_yaml(msg.source_floor_control_signal, out);
    out << "\n";
  }

  // member: target_floor_control_signal
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "target_floor_control_signal: ";
    rosidl_generator_traits::value_to_yaml(msg.target_floor_control_signal, out);
    out << "\n";
  }

  // member: source_floor
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "source_floor: ";
    rosidl_generator_traits::value_to_yaml(msg.source_floor, out);
    out << "\n";
  }

  // member: target_floor
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "target_floor: ";
    rosidl_generator_traits::value_to_yaml(msg.target_floor, out);
    out << "\n";
  }

  // member: departure_acceleration
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "departure_acceleration: ";
    rosidl_generator_traits::value_to_yaml(msg.departure_acceleration, out);
    out << "\n";
  }

  // member: arrival_acceleration
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "arrival_acceleration: ";
    rosidl_generator_traits::value_to_yaml(msg.arrival_acceleration, out);
    out << "\n";
  }

  // member: target_velocity
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "target_velocity: ";
    rosidl_generator_traits::value_to_yaml(msg.target_velocity, out);
    out << "\n";
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const ElevatorCtrlCmd & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace msg

}  // namespace morai_msgs

namespace rosidl_generator_traits
{

[[deprecated("use morai_msgs::msg::to_block_style_yaml() instead")]]
inline void to_yaml(
  const morai_msgs::msg::ElevatorCtrlCmd & msg,
  std::ostream & out, size_t indentation = 0)
{
  morai_msgs::msg::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use morai_msgs::msg::to_yaml() instead")]]
inline std::string to_yaml(const morai_msgs::msg::ElevatorCtrlCmd & msg)
{
  return morai_msgs::msg::to_yaml(msg);
}

template<>
inline const char * data_type<morai_msgs::msg::ElevatorCtrlCmd>()
{
  return "morai_msgs::msg::ElevatorCtrlCmd";
}

template<>
inline const char * name<morai_msgs::msg::ElevatorCtrlCmd>()
{
  return "morai_msgs/msg/ElevatorCtrlCmd";
}

template<>
struct has_fixed_size<morai_msgs::msg::ElevatorCtrlCmd>
  : std::integral_constant<bool, has_fixed_size<std_msgs::msg::Header>::value> {};

template<>
struct has_bounded_size<morai_msgs::msg::ElevatorCtrlCmd>
  : std::integral_constant<bool, has_bounded_size<std_msgs::msg::Header>::value> {};

template<>
struct is_message<morai_msgs::msg::ElevatorCtrlCmd>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // MORAI_MSGS__MSG__DETAIL__ELEVATOR_CTRL_CMD__TRAITS_HPP_
