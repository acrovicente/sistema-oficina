"""
Oficina API Backend Tests
Tests for: Auth, Usuarios, Veiculos, Servicos, Agendamentos, Dashboard, Ranking
"""
import pytest
import requests
import os
from datetime import date

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials
ADMIN_EMAIL = "admin@oficina.com"
ADMIN_SENHA = "admin123"
MECANICO1_EMAIL = "carlos@oficina.com"
MECANICO1_SENHA = "mec123"
MECANICO2_EMAIL = "joao@oficina.com"
MECANICO2_SENHA = "mec123"


class TestAuth:
    """Authentication endpoint tests - /api/auth/login and /api/auth/me"""
    
    def test_login_admin_success(self):
        """POST /api/auth/login with admin credentials"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL,
            "senha": ADMIN_SENHA
        })
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()
        assert "token" in data, "Response should contain token"
        assert "user" in data, "Response should contain user"
        assert data["user"]["email"] == ADMIN_EMAIL
        assert data["user"]["tipo"] == "admin"
        print(f"✓ Admin login successful: {data['user']['nome']}")
    
    def test_login_mecanico_success(self):
        """POST /api/auth/login with mecanico credentials"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": MECANICO1_EMAIL,
            "senha": MECANICO1_SENHA
        })
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()
        assert "token" in data
        assert data["user"]["tipo"] == "mecanico"
        print(f"✓ Mecanico login successful: {data['user']['nome']}")
    
    def test_login_invalid_credentials(self):
        """POST /api/auth/login with wrong password"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL,
            "senha": "wrongpassword"
        })
        assert response.status_code == 401, f"Expected 401, got {response.status_code}"
        print("✓ Invalid credentials rejected correctly")
    
    def test_login_nonexistent_user(self):
        """POST /api/auth/login with non-existent email"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "nonexistent@oficina.com",
            "senha": "anypassword"
        })
        assert response.status_code == 401, f"Expected 401, got {response.status_code}"
        print("✓ Non-existent user rejected correctly")
    
    def test_auth_me_with_valid_token(self):
        """GET /api/auth/me returns logged user"""
        # First login
        login_resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL,
            "senha": ADMIN_SENHA
        })
        token = login_resp.json()["token"]
        
        # Then get /me
        response = requests.get(f"{BASE_URL}/api/auth/me", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert data["email"] == ADMIN_EMAIL
        assert "senha" not in data, "Password should not be returned"
        print(f"✓ /auth/me returned user: {data['nome']}")
    
    def test_auth_me_without_token(self):
        """GET /api/auth/me without token should fail"""
        response = requests.get(f"{BASE_URL}/api/auth/me")
        assert response.status_code == 401, f"Expected 401, got {response.status_code}"
        print("✓ /auth/me without token rejected correctly")


class TestUsuarios:
    """User management tests - /api/usuarios"""
    
    @pytest.fixture
    def admin_token(self):
        resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL, "senha": ADMIN_SENHA
        })
        return resp.json()["token"]
    
    @pytest.fixture
    def mecanico_token(self):
        resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": MECANICO1_EMAIL, "senha": MECANICO1_SENHA
        })
        return resp.json()["token"]
    
    def test_list_usuarios_as_admin(self, admin_token):
        """GET /api/usuarios as admin"""
        response = requests.get(f"{BASE_URL}/api/usuarios", headers={
            "Authorization": f"Bearer {admin_token}"
        })
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 3, "Should have at least 3 seeded users"
        # Verify no passwords returned
        for user in data:
            assert "senha" not in user, "Password should not be returned"
        print(f"✓ Listed {len(data)} usuarios")
    
    def test_list_usuarios_as_mecanico(self, mecanico_token):
        """GET /api/usuarios as mecanico (should work)"""
        response = requests.get(f"{BASE_URL}/api/usuarios", headers={
            "Authorization": f"Bearer {mecanico_token}"
        })
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("✓ Mecanico can list usuarios")
    
    def test_create_usuario_as_admin(self, admin_token):
        """POST /api/usuarios - admin creates mecanico"""
        import uuid
        unique_email = f"TEST_mecanico_{uuid.uuid4().hex[:8]}@oficina.com"
        response = requests.post(f"{BASE_URL}/api/usuarios", 
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "nome": "TEST Mecanico Novo",
                "email": unique_email,
                "senha": "test123",
                "tipo": "mecanico"
            }
        )
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()
        assert data["email"] == unique_email
        assert data["tipo"] == "mecanico"
        assert "id" in data
        print(f"✓ Created new mecanico: {data['nome']}")
        return data["id"]
    
    def test_create_usuario_as_mecanico_forbidden(self, mecanico_token):
        """POST /api/usuarios - mecanico cannot create users (403)"""
        response = requests.post(f"{BASE_URL}/api/usuarios",
            headers={"Authorization": f"Bearer {mecanico_token}"},
            json={
                "nome": "Should Fail",
                "email": "shouldfail@oficina.com",
                "senha": "test123",
                "tipo": "mecanico"
            }
        )
        assert response.status_code == 403, f"Expected 403, got {response.status_code}"
        print("✓ Mecanico cannot create users (403)")


class TestVeiculos:
    """Vehicle management tests - /api/veiculos"""
    
    @pytest.fixture
    def admin_token(self):
        resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL, "senha": ADMIN_SENHA
        })
        return resp.json()["token"]
    
    def test_list_veiculos(self, admin_token):
        """GET /api/veiculos - list all vehicles"""
        response = requests.get(f"{BASE_URL}/api/veiculos", headers={
            "Authorization": f"Bearer {admin_token}"
        })
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 3, "Should have at least 3 seeded vehicles"
        print(f"✓ Listed {len(data)} veiculos")
    
    def test_search_veiculos_by_placa(self, admin_token):
        """GET /api/veiculos?q=ABC - search by placa"""
        response = requests.get(f"{BASE_URL}/api/veiculos?q=ABC", headers={
            "Authorization": f"Bearer {admin_token}"
        })
        assert response.status_code == 200
        data = response.json()
        # Should find at least one with ABC in placa
        assert any("ABC" in v.get("placa", "") for v in data), "Should find vehicle with ABC in placa"
        print(f"✓ Search by placa returned {len(data)} results")
    
    def test_search_veiculos_by_cliente(self, admin_token):
        """GET /api/veiculos?q=Maria - search by cliente_nome"""
        response = requests.get(f"{BASE_URL}/api/veiculos?q=Maria", headers={
            "Authorization": f"Bearer {admin_token}"
        })
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1, "Should find at least one vehicle for Maria"
        print(f"✓ Search by cliente returned {len(data)} results")
    
    def test_create_veiculo(self, admin_token):
        """POST /api/veiculos - create new vehicle"""
        import uuid
        placa = f"TEST-{uuid.uuid4().hex[:4].upper()}"
        response = requests.post(f"{BASE_URL}/api/veiculos",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "cliente_nome": "TEST Cliente Novo",
                "telefone": "(11) 99999-0000",
                "modelo": "Honda Civic 2023",
                "placa": placa
            }
        )
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()
        assert data["placa"] == placa
        assert "id" in data
        print(f"✓ Created veiculo: {data['modelo']} - {data['placa']}")


class TestServicos:
    """Service types tests - /api/servicos"""
    
    @pytest.fixture
    def admin_token(self):
        resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL, "senha": ADMIN_SENHA
        })
        return resp.json()["token"]
    
    def test_list_servicos(self, admin_token):
        """GET /api/servicos - list all service types"""
        response = requests.get(f"{BASE_URL}/api/servicos", headers={
            "Authorization": f"Bearer {admin_token}"
        })
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 6, "Should have at least 6 seeded services"
        # Verify structure
        for s in data:
            assert "id" in s
            assert "nome" in s
            assert "cor" in s
        print(f"✓ Listed {len(data)} servicos: {[s['nome'] for s in data]}")


class TestAgendamentos:
    """Appointment management tests - /api/agendamentos"""
    
    @pytest.fixture
    def admin_token(self):
        resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL, "senha": ADMIN_SENHA
        })
        return resp.json()["token"]
    
    @pytest.fixture
    def mecanico1_data(self):
        resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": MECANICO1_EMAIL, "senha": MECANICO1_SENHA
        })
        data = resp.json()
        return {"token": data["token"], "id": data["user"]["id"]}
    
    @pytest.fixture
    def mecanico2_data(self):
        resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": MECANICO2_EMAIL, "senha": MECANICO2_SENHA
        })
        data = resp.json()
        return {"token": data["token"], "id": data["user"]["id"]}
    
    @pytest.fixture
    def test_data(self, admin_token):
        """Get IDs for creating agendamentos"""
        veiculos = requests.get(f"{BASE_URL}/api/veiculos", headers={
            "Authorization": f"Bearer {admin_token}"
        }).json()
        servicos = requests.get(f"{BASE_URL}/api/servicos", headers={
            "Authorization": f"Bearer {admin_token}"
        }).json()
        usuarios = requests.get(f"{BASE_URL}/api/usuarios", headers={
            "Authorization": f"Bearer {admin_token}"
        }).json()
        mecanicos = [u for u in usuarios if u["tipo"] == "mecanico"]
        return {
            "veiculo_id": veiculos[0]["id"],
            "servico_id": servicos[0]["id"],
            "mecanico_id": mecanicos[0]["id"],
            "mecanico2_id": mecanicos[1]["id"] if len(mecanicos) > 1 else mecanicos[0]["id"]
        }
    
    def test_list_agendamentos_by_date(self, admin_token):
        """GET /api/agendamentos?data=YYYY-MM-DD returns enriched data"""
        today = date.today().isoformat()
        response = requests.get(f"{BASE_URL}/api/agendamentos?data={today}", headers={
            "Authorization": f"Bearer {admin_token}"
        })
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert isinstance(data, list)
        # Check enrichment
        if len(data) > 0:
            ag = data[0]
            assert "veiculo" in ag, "Should have enriched veiculo"
            assert "mecanico" in ag, "Should have enriched mecanico"
            assert "servico" in ag, "Should have enriched servico"
            assert "criador" in ag, "Should have enriched criador"
            print(f"✓ Listed {len(data)} agendamentos with enriched data")
        else:
            print("✓ No agendamentos for today (empty list)")
    
    def test_create_agendamento_success(self, admin_token, test_data):
        """POST /api/agendamentos - create successfully"""
        # Use a time slot unlikely to conflict
        response = requests.post(f"{BASE_URL}/api/agendamentos",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "veiculo_id": test_data["veiculo_id"],
                "mecanico_id": test_data["mecanico2_id"],  # Use mecanico2 to avoid conflicts
                "servico_id": test_data["servico_id"],
                "descricao": "TEST agendamento",
                "data": "2026-01-25",  # Future date
                "hora_inicio": "16:00",
                "hora_fim": "18:00"
            }
        )
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()
        assert data["status"] == "pendente"
        assert "veiculo" in data, "Should return enriched data"
        print(f"✓ Created agendamento: {data['id']}")
        return data["id"]
    
    def test_create_agendamento_conflict_409(self, admin_token, test_data):
        """POST /api/agendamentos - conflict returns 409"""
        # First create an agendamento
        first = requests.post(f"{BASE_URL}/api/agendamentos",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "veiculo_id": test_data["veiculo_id"],
                "mecanico_id": test_data["mecanico_id"],
                "servico_id": test_data["servico_id"],
                "descricao": "TEST first",
                "data": "2026-01-26",
                "hora_inicio": "08:00",
                "hora_fim": "10:00"
            }
        )
        assert first.status_code == 200, f"First agendamento failed: {first.text}"
        
        # Try to create overlapping agendamento for same mecanico
        conflict = requests.post(f"{BASE_URL}/api/agendamentos",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "veiculo_id": test_data["veiculo_id"],
                "mecanico_id": test_data["mecanico_id"],  # Same mecanico
                "servico_id": test_data["servico_id"],
                "descricao": "TEST conflict",
                "data": "2026-01-26",  # Same date
                "hora_inicio": "09:00",  # Overlaps with 08:00-10:00
                "hora_fim": "11:00"
            }
        )
        assert conflict.status_code == 409, f"Expected 409 conflict, got {conflict.status_code}: {conflict.text}"
        print("✓ Conflict detection working (409)")
    
    def test_mecanico_sees_only_own_agendamentos(self, admin_token, mecanico1_data, mecanico2_data, test_data):
        """Mecanico only sees their own agendamentos (server-side filter)"""
        # Create agendamento for mecanico1
        requests.post(f"{BASE_URL}/api/agendamentos",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "veiculo_id": test_data["veiculo_id"],
                "mecanico_id": mecanico1_data["id"],
                "servico_id": test_data["servico_id"],
                "descricao": "TEST for mecanico1",
                "data": "2026-01-27",
                "hora_inicio": "08:00",
                "hora_fim": "10:00"
            }
        )
        
        # Create agendamento for mecanico2
        requests.post(f"{BASE_URL}/api/agendamentos",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "veiculo_id": test_data["veiculo_id"],
                "mecanico_id": mecanico2_data["id"],
                "servico_id": test_data["servico_id"],
                "descricao": "TEST for mecanico2",
                "data": "2026-01-27",
                "hora_inicio": "10:00",
                "hora_fim": "12:00"
            }
        )
        
        # Mecanico1 should only see their own
        resp1 = requests.get(f"{BASE_URL}/api/agendamentos?data=2026-01-27", headers={
            "Authorization": f"Bearer {mecanico1_data['token']}"
        })
        assert resp1.status_code == 200
        data1 = resp1.json()
        for ag in data1:
            assert ag["mecanico_id"] == mecanico1_data["id"], "Mecanico1 should only see own agendamentos"
        
        # Mecanico2 should only see their own
        resp2 = requests.get(f"{BASE_URL}/api/agendamentos?data=2026-01-27", headers={
            "Authorization": f"Bearer {mecanico2_data['token']}"
        })
        assert resp2.status_code == 200
        data2 = resp2.json()
        for ag in data2:
            assert ag["mecanico_id"] == mecanico2_data["id"], "Mecanico2 should only see own agendamentos"
        
        print("✓ Mecanico filter working correctly")
    
    def test_update_agendamento_status(self, admin_token, test_data):
        """PUT /api/agendamentos/:id - update status"""
        # Create agendamento
        create_resp = requests.post(f"{BASE_URL}/api/agendamentos",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "veiculo_id": test_data["veiculo_id"],
                "mecanico_id": test_data["mecanico_id"],
                "servico_id": test_data["servico_id"],
                "descricao": "TEST status update",
                "data": "2026-01-28",
                "hora_inicio": "08:00",
                "hora_fim": "10:00"
            }
        )
        ag_id = create_resp.json()["id"]
        
        # Update to andamento
        update1 = requests.put(f"{BASE_URL}/api/agendamentos/{ag_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"status": "andamento"}
        )
        assert update1.status_code == 200
        assert update1.json()["status"] == "andamento"
        
        # Update to concluido
        update2 = requests.put(f"{BASE_URL}/api/agendamentos/{ag_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"status": "concluido"}
        )
        assert update2.status_code == 200
        assert update2.json()["status"] == "concluido"
        
        print("✓ Status update working: pendente -> andamento -> concluido")
    
    def test_mecanico_cannot_edit_others_agendamento(self, admin_token, mecanico1_data, mecanico2_data, test_data):
        """Mecanico cannot edit another mecanico's agendamento (403)"""
        # Create agendamento for mecanico2
        create_resp = requests.post(f"{BASE_URL}/api/agendamentos",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "veiculo_id": test_data["veiculo_id"],
                "mecanico_id": mecanico2_data["id"],
                "servico_id": test_data["servico_id"],
                "descricao": "TEST belongs to mecanico2",
                "data": "2026-01-29",
                "hora_inicio": "08:00",
                "hora_fim": "10:00"
            }
        )
        ag_id = create_resp.json()["id"]
        
        # Mecanico1 tries to update mecanico2's agendamento
        update_resp = requests.put(f"{BASE_URL}/api/agendamentos/{ag_id}",
            headers={"Authorization": f"Bearer {mecanico1_data['token']}"},
            json={"status": "andamento"}
        )
        assert update_resp.status_code == 403, f"Expected 403, got {update_resp.status_code}"
        print("✓ Mecanico cannot edit other's agendamento (403)")
    
    def test_delete_agendamento_admin_only(self, admin_token, mecanico1_data, test_data):
        """DELETE /api/agendamentos/:id - only admin can delete"""
        # Create agendamento
        create_resp = requests.post(f"{BASE_URL}/api/agendamentos",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "veiculo_id": test_data["veiculo_id"],
                "mecanico_id": mecanico1_data["id"],
                "servico_id": test_data["servico_id"],
                "descricao": "TEST to delete",
                "data": "2026-01-30",
                "hora_inicio": "08:00",
                "hora_fim": "10:00"
            }
        )
        ag_id = create_resp.json()["id"]
        
        # Mecanico tries to delete (should fail)
        delete_mec = requests.delete(f"{BASE_URL}/api/agendamentos/{ag_id}",
            headers={"Authorization": f"Bearer {mecanico1_data['token']}"}
        )
        assert delete_mec.status_code == 403, f"Expected 403, got {delete_mec.status_code}"
        
        # Admin deletes (should succeed)
        delete_admin = requests.delete(f"{BASE_URL}/api/agendamentos/{ag_id}",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert delete_admin.status_code == 200, f"Expected 200, got {delete_admin.status_code}"
        
        print("✓ Delete: mecanico=403, admin=200")


class TestDashboard:
    """Dashboard endpoint tests - /api/dashboard"""
    
    @pytest.fixture
    def admin_token(self):
        resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL, "senha": ADMIN_SENHA
        })
        return resp.json()["token"]
    
    def test_dashboard_returns_stats(self, admin_token):
        """GET /api/dashboard returns {total, por_status}"""
        today = date.today().isoformat()
        response = requests.get(f"{BASE_URL}/api/dashboard?data={today}", headers={
            "Authorization": f"Bearer {admin_token}"
        })
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert "total" in data, "Should have total"
        assert "por_status" in data, "Should have por_status"
        assert "pendente" in data["por_status"]
        assert "andamento" in data["por_status"]
        assert "concluido" in data["por_status"]
        assert "atrasado" in data["por_status"]
        print(f"✓ Dashboard: total={data['total']}, por_status={data['por_status']}")


class TestRanking:
    """Ranking endpoint tests - /api/ranking"""
    
    @pytest.fixture
    def admin_token(self):
        resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL, "senha": ADMIN_SENHA
        })
        return resp.json()["token"]
    
    def test_ranking_returns_mecanicos_sorted(self, admin_token):
        """GET /api/ranking returns mecanicos with concluidos desc"""
        response = requests.get(f"{BASE_URL}/api/ranking", headers={
            "Authorization": f"Bearer {admin_token}"
        })
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert isinstance(data, list)
        # Verify structure if there are results
        if len(data) > 0:
            for item in data:
                assert "mecanico" in item, "Should have mecanico object"
                assert "concluidos" in item, "Should have concluidos count"
            # Verify sorted descending
            if len(data) > 1:
                for i in range(len(data) - 1):
                    assert data[i]["concluidos"] >= data[i+1]["concluidos"], "Should be sorted desc"
        print(f"✓ Ranking returned {len(data)} mecanicos")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
