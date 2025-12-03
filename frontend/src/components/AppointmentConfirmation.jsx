import { Calendar, Clock, User, Phone, Mail, CheckCircle } from 'lucide-react';

const AppointmentConfirmation = ({ appointment }) => {
  if (!appointment) return null;

  // Parse appointment details from the confirmation message
  const parseDetails = (details) => {
    const dateMatch = details.match(/Date: ([^\n]+)/);
    const timeMatch = details.match(/Time: ([^\n]+)/);
    const nameMatch = details.match(/Patient: ([^\n]+)/);
    const phoneMatch = details.match(/Phone: ([^\n]+)/);
    const emailMatch = details.match(/Email: ([^\n]+)/);

    return {
      date: dateMatch ? dateMatch[1] : '',
      time: timeMatch ? timeMatch[1] : '',
      name: nameMatch ? nameMatch[1] : '',
      phone: phoneMatch ? phoneMatch[1] : '',
      email: emailMatch ? emailMatch[1] : ''
    };
  };

  const details = parseDetails(appointment.details);

  return (
    <div className="bg-green-50 border-t border-green-200 px-6 py-4">
      <div className="flex items-center space-x-2 mb-3">
        <CheckCircle className="text-green-600" size={24} />
        <h3 className="text-lg font-semibold text-green-800">
          Appointment Confirmed!
        </h3>
      </div>

      <div className="bg-white rounded-lg p-4 shadow-sm">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-sm">
          <div className="flex items-center space-x-2">
            <Calendar className="text-blue-600" size={16} />
            <span className="text-gray-600">Date:</span>
            <span className="font-medium text-gray-800">{details.date}</span>
          </div>

          <div className="flex items-center space-x-2">
            <Clock className="text-blue-600" size={16} />
            <span className="text-gray-600">Time:</span>
            <span className="font-medium text-gray-800">{details.time}</span>
          </div>

          <div className="flex items-center space-x-2">
            <User className="text-blue-600" size={16} />
            <span className="text-gray-600">Patient:</span>
            <span className="font-medium text-gray-800">{details.name}</span>
          </div>

          <div className="flex items-center space-x-2">
            <Phone className="text-blue-600" size={16} />
            <span className="text-gray-600">Phone:</span>
            <span className="font-medium text-gray-800">{details.phone}</span>
          </div>

          <div className="flex items-center space-x-2 md:col-span-2">
            <Mail className="text-blue-600" size={16} />
            <span className="text-gray-600">Email:</span>
            <span className="font-medium text-gray-800">{details.email}</span>
          </div>
        </div>

        <div className="mt-4 pt-3 border-t border-gray-200">
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-600">Confirmation Code:</span>
            <span className="text-lg font-bold text-blue-600">
              {appointment.confirmationCode}
            </span>
          </div>
        </div>

        <div className="mt-3 text-xs text-gray-500 text-center">
          A confirmation email has been sent to {details.email}
        </div>
      </div>
    </div>
  );
};

export default AppointmentConfirmation;
