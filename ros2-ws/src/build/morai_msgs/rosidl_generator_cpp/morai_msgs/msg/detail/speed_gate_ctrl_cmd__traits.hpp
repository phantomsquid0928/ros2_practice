// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from morai_msgs:msg/SpeedGateCtrlCmd.idl
// generated code does not contain a copyright notice

#ifndef MORAI_MSGS__MSG__DETAIL__SPEED_GATE_CTRL_CMD__TRAITS_HPP_
#define MORAI_MSGS__MSG__DETAIL__SPEED_GATE_CTRL_CMD__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "morai_msgs/msg/detail/speed_gate_ctrl_cmd__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

// Include directives for member types
// Member 'header'
#include "std_msgs/msg/detail/header__traits.hpp"

namespace morai_msgs
{

namespace msg
{

inline void to_flow_style_yaml(
  const SpeedGateCtrlCmd & msg,
  std::ostream & out)
{
  out << "{";
  // member: header
  {
    out << "header: ";
    to_flow_style_yaml(msg.header, out);
    out << ", ";
  }

  // member: id
  {
    if (msg.id.size() == 0) {
      out << "id: []";
    } else {
      out << "id: [";
      size_t pending_items = msg.id.size();
      for (auto item : msg.id) {
        rosidl_generator_traits::value_to_yaml(item, out);
        if (--pending_items > 0) {
          out << ", ";
        }
      }
      out << "]";
    }
    out << ", ";
  }

  // member: open_signal
  {
    if (msg.open_signal.size() == 0) {
      out << "open_signal: []";
    } else {
      out << "open_signal: [";
      size_t pending_items = msg.open_signal.size();
      for (auto item : msg.open_signal) {
        rosidl_generator_traits::value_to_yaml(item, out);
        if (--pending_items > 0) {
          out << ", ";
        }
      }
      out << "]";
    }
    out << ", ";
  }

  // member: close_signal
  {
    if (msg.close_signal.size() == 0) {
      out << "close_signal: []";
    } else {
      out << "close_signal: [";
      size_t pending_items = msg.close_signal.size();
      for (auto item : msg.close_signal) {
        rosidl_generator_traits::value_to_yaml(item, out);
        if (--pending_items > 0) {
          out << ", ";
        }
      }
      out << "]";
    }
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const SpeedGateCtrlCmd & msg,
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

  // member: id
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    if (msg.id.size() == 0) {
      out << "id: []\n";
    } else {
      out << "id:\n";
      for (auto item : msg.id) {
        if (indentation > 0) {
          out << std::string(indentation, ' ');
        }
        out << "- ";
        rosidl_generator_traits::value_to_yaml(item, out);
        out << "\n";
      }
    }
  }

  // member: open_signal
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    if (msg.open_signal.size() == 0) {
      out << "open_signal: []\n";
    } else {
      out << "open_signal:\n";
      for (auto item : msg.open_signal) {
        if (indentation > 0) {
          out << std::string(indentation, ' ');
        }
        out << "- ";
        rosidl_generator_traits::value_to_yaml(item, out);
        out << "\n";
      }
    }
  }

  // member: close_signal
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    if (msg.close_signal.size() == 0) {
      out << "close_signal: []\n";
    } else {
      out << "close_signal:\n";
      for (auto item : msg.close_signal) {
        if (indentation > 0) {
          out << std::string(indentation, ' ');
        }
        out << "- ";
        rosidl_generator_traits::value_to_yaml(item, out);
        out << "\n";
      }
    }
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const SpeedGateCtrlCmd & msg, bool use_flow_style = false)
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
  const morai_msgs::msg::SpeedGateCtrlCmd & msg,
  std::ostream & out, size_t indentation = 0)
{
  morai_msgs::msg::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use morai_msgs::msg::to_yaml() instead")]]
inline std::string to_yaml(const morai_msgs::msg::SpeedGateCtrlCmd & msg)
{
  return morai_msgs::msg::to_yaml(msg);
}

template<>
inline const char * data_type<morai_msgs::msg::SpeedGateCtrlCmd>()
{
  return "morai_msgs::msg::SpeedGateCtrlCmd";
}

template<>
inline const char * name<morai_msgs::msg::SpeedGateCtrlCmd>()
{
  return "morai_msgs/msg/SpeedGateCtrlCmd";
}

template<>
struct has_fixed_size<morai_msgs::msg::SpeedGateCtrlCmd>
  : std::integral_constant<bool, false> {};

template<>
struct has_bounded_size<morai_msgs::msg::SpeedGateCtrlCmd>
  : std::integral_constant<bool, false> {};

template<>
struct is_message<morai_msgs::msg::SpeedGateCtrlCmd>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // MORAI_MSGS__MSG__DETAIL__SPEED_GATE_CTRL_CMD__TRAITS_HPP_
