package pe.edu.cibertec.gestionpersonales.service;

import pe.edu.cibertec.gestionpersonales.dto.LoginRequest;
import pe.edu.cibertec.gestionpersonales.dto.LoginResponse;

public interface AuthService {
    LoginResponse login(LoginRequest request);
}
