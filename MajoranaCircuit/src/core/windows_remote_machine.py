class WindowsRemoteMachine:
    def send_command(self, photonic_stream, command):
        photonic_stream.apply(command)
